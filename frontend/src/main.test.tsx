// @vitest-environment jsdom
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { cleanup, render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { App } from './main';
import { localNow } from './TripPlanner';
import * as f from './test/fixtures';

const json = (data: unknown, status = 200) => new Response(JSON.stringify(data), { status });
const request = vi.fn<(url: string, init: RequestInit) => Promise<Response>>();
const recognize = vi.fn<() => Promise<Response>>();
const itinerary = vi.fn<() => Promise<Response>>();
const revoke = vi.fn();
beforeEach(() => {
  vi.stubGlobal('fetch', request);
  Object.assign(URL, { createObjectURL: () => 'blob:photo', revokeObjectURL: revoke });
  HTMLImageElement.prototype.decode = vi.fn().mockResolvedValue(undefined);
  recognize.mockResolvedValue(json(f.candidate));
  itinerary.mockResolvedValue(json(f.short));
  request.mockImplementation(async (url) => {
    if (url === '/catalog') return json(f.catalog);
    if (url === '/places') return json(f.places);
    if (url === '/recognitions') return recognize();
    if (url === '/itineraries') return itinerary();
    if (url === '/map') return json(f.emptyMap);
    if (url.startsWith('/entities/'))
      return json(f.catalog.find((item) => url.endsWith('/' + item.id)));
    throw Error(url);
  });
});
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.resetAllMocks();
  vi.restoreAllMocks();
});
const button = (name: string | RegExp) => screen.findByRole('button', { name });
async function click(name: string | RegExp) {
  fireEvent.click(await button(name));
}
function upload(type = 'image/jpeg', content = 'image') {
  fireEvent.change(screen.getByLabelText('Photo'), {
    target: { files: [new File([content], 'photo.jpg', { type })] },
  });
}
async function photo() {
  render(<App />);
  await click('Identifier un monument');
  upload();
  await click('Analyser la photo');
}
async function plan() {
  await photo();
  await click('Préparer ma promenade');
}
const submit = () => click('Créer mon itinéraire');

it('attend le catalogue vide puis le recharge', async () => {
  let finish!: (r: Response) => void;
  request.mockImplementationOnce(
    () =>
      new Promise((resolve) => {
        finish = resolve;
      }),
  );
  render(<App />);
  await click('Identifier un monument');
  await click('Explorer les monuments');
  expect(screen.getByText('Chargement du catalogue…')).toBeTruthy();
  expect(screen.queryByText(/Aucune fiche/)).toBeNull();
  finish(json([]));
  await click('Recharger le catalogue');
  expect(await button(/artisanat Zellige/i)).toBeTruthy();
});
it('retrouve un alias, sa source, le décor et le départ lié', async () => {
  render(<App />);
  await click('Identifier un monument');
  await click('Explorer les monuments');
  fireEvent.change(screen.getByRole('searchbox'), { target: { value: 'zellij' } });
  await click(/Zellige/);
  expect(await screen.findByText(/restauration du palais/)).toBeTruthy();
  fireEvent.click(screen.getByText('Sources et références'));
  expect(screen.getByRole('link', { name: /À propos du musée/ }).getAttribute('href')).toBe(
    'https://fnm.ma/museums/37',
  );
  await click('Dar Jamaï');
  expect(await screen.findByText(/Zellige · Décor/)).toBeTruthy();
  await click('Préparer ma promenade');
  expect((screen.getByLabelText('Départ') as HTMLSelectElement).value).toBe('dar-jamai');
  expect(request).toHaveBeenCalledWith('/entities/zellige', expect.anything());
});
it('réessaie après image invalide et ouvre directement le seul candidat', async () => {
  recognize.mockResolvedValueOnce(json(f.invalidImage, 422));
  await photo();
  await screen.findByText(/Image invalide/);
  upload('image/webp');
  await click('Analyser la photo');
  const title = await screen.findByRole('heading', { name: 'Bab Mansour' });
  expect(document.activeElement).toBe(title);
  expect(screen.getByText(/Présence sur place/)).toBeTruthy();
  expect(recognize).toHaveBeenCalledTimes(2);
  const body = request.mock.calls.find(([url]) => url === '/recognitions')![1].body as FormData;
  expect(body.get('kind')).toBe('monument');
  expect(body.get('photo')).toBeInstanceOf(File);
  cleanup();
  expect(revoke).toHaveBeenCalledWith('blob:photo');
});
it('annule la première photo et ignore une réponse tardive même après correction', async () => {
  let finish!: (r: Response) => void;
  recognize
    .mockImplementationOnce(
      () =>
        new Promise((resolve) => {
          finish = resolve;
        }),
    )
    .mockResolvedValueOnce(json(f.uncertain));
  await photo();
  const signal = request.mock.calls.find(([url]) => url === '/recognitions')![1].signal;
  expect(screen.getByText(/Analyse en cours/)).toBeTruthy();
  upload('image/png');
  await click('Analyser la photo');
  expect(signal?.aborted).toBe(true);
  await screen.findByText(/suffisamment de confiance/);
  await act(async () => finish(json(f.candidate)));
  expect(screen.queryByText('Bab Mansour')).toBeNull();
  await click('Explorer les monuments');
  await click(/Zellige/);
  expect(await screen.findByText(/restauration du palais/)).toBeTruthy();
});
it('conserve la recherche manuelle en cas de panne du modèle ou de recherche vide', async () => {
  recognize.mockResolvedValueOnce(json(f.unavailable));
  await photo();
  await screen.findByText(/modèle visuel est indisponible/);
  await click('Explorer les monuments');
  fireEvent.change(screen.getByRole('searchbox'), { target: { value: 'inconnu' } });
  expect(screen.getByText('Aucune fiche trouvée.')).toBeTruthy();
  fireEvent.change(screen.getByRole('searchbox'), { target: { value: '' } });
  expect(await button(/Zellige/)).toBeTruthy();
});
it('rejoint photo, catalogue et retour au clavier', async () => {
  const user = userEvent.setup();
  render(<App />);
  await click('Identifier un monument');
  await user.tab();
  expect(document.activeElement).toBe(await button('Prendre une photo'));
  await user.tab();
  expect(document.activeElement).toBe(await button('Choisir une image'));
  await user.tab();
  await user.keyboard('{Enter}');
  await user.tab();
  expect(document.activeElement).toBe(screen.getByRole('searchbox'));
  await user.tab({ shift: true });
  expect(document.activeElement).toBe(await button('Retour'));
  await user.keyboard('{Enter}');
  await screen.findByRole('heading', { name: /Quel monument/ });
});
it('ne sélectionne aucun des anciens candidats', async () => {
  recognize.mockResolvedValueOnce(json(f.multiple));
  await photo();
  await screen.findByText(/suffisamment de confiance/);
  expect(request.mock.calls.some(([url]) => url.startsWith('/entities'))).toBe(false);
  expect(screen.queryByText('Dar Jamaï')).toBeNull();
});
it.each([
  [411, /taille de la photo est requise/],
  [413, /dépasse 5 Mio/],
  [503, /momentanément indisponible/],
] as const)('traite HTTP %s', async (status, message) => {
  recognize.mockResolvedValueOnce(json({}, status));
  await photo();
  expect(await screen.findByText(message)).toBeTruthy();
});
it('explique aussi le dépassement signalé en 422 par le pilote', async () => {
  recognize.mockResolvedValueOnce(json({ detail: 'La photo dépasse 5 Mio.' }, 422));
  await photo();
  expect(await screen.findByText(/dépasse 5 Mio/)).toBeTruthy();
});
it('distingue une panne réseau du doute', async () => {
  recognize.mockRejectedValueOnce(f.networkError);
  await photo();
  expect(await screen.findByText(/Connexion au service/)).toBeTruthy();
  await click('Réessayer');
  await screen.findByRole('heading', { name: 'Bab Mansour' });
});
it('filtre le type, les octets et les pixels avant tout envoi', async () => {
  render(<App />);
  await click('Identifier un monument');
  upload('image/gif');
  await screen.findByText(/Choisissez une image JPEG/);
  upload('image/jpeg', 'a'.repeat(5242881));
  await screen.findByText(/dépasse 5 Mio/);
  vi.spyOn(HTMLImageElement.prototype, 'naturalWidth', 'get').mockReturnValue(4001);
  vi.spyOn(HTMLImageElement.prototype, 'naturalHeight', 'get').mockReturnValue(4000);
  upload();
  await screen.findByText(/dépasse 16 mégapixels/);
  expect(recognize).not.toHaveBeenCalled();
});
it('accepte un JPEG avec MIME vide après décodage', async () => {
  render(<App />);
  await click('Identifier un monument');
  upload('');
  await click('Analyser la photo');
  expect(await screen.findByRole('heading', { name: 'Bab Mansour' })).toBeTruthy();
});
it('demande la caméra après action et propose le fichier après refus', async () => {
  const getUserMedia = vi.fn().mockRejectedValue(new DOMException('', 'NotAllowedError'));
  Object.defineProperty(navigator, 'mediaDevices', { configurable: true, value: { getUserMedia } });
  render(<App />);
  await click('Identifier un monument');
  expect(getUserMedia).not.toHaveBeenCalled();
  await click('Prendre une photo');
  await screen.findByText(/caméra refusé/);
  expect(await button('Choisir une image')).toBeTruthy();
});
it.each([404, 503])('réessaie la même fiche après HTTP %s', async (status) => {
  render(<App />);
  await click('Identifier un monument');
  await click('Explorer les monuments');
  request.mockResolvedValueOnce(json({}, status));
  await click(/monument Bab Mansour/i);
  await click('Réessayer la fiche');
  await screen.findByRole('heading', { name: 'Bab Mansour' });
  expect(request.mock.calls.filter(([url]) => url === '/entities/bab-mansour')).toHaveLength(2);
});
it('utilise la date de Casablanca indépendamment du poste', () => {
  expect(localNow(new Date('2026-12-22T23:30Z'))).toEqual({ day: '2026-12-23', start: '00:30' });
});
it('envoie deux budgets, garde les choix et affiche les étapes sans fond de carte', async () => {
  itinerary.mockResolvedValueOnce(json(f.short)).mockResolvedValueOnce(json(f.artisan));
  await plan();
  fireEvent.click(screen.getByLabelText('Choisir une date et une heure'));
  fireEvent.change(screen.getByLabelText('Date'), { target: { value: '2026-12-23' } });
  fireEvent.change(screen.getByLabelText('Heure à Meknès'), { target: { value: '10:00' } });
  fireEvent.click(screen.getByLabelText('1 h'));
  fireEvent.click(screen.getByLabelText('Artisanat'));
  fireEvent.click(screen.getByLabelText('Dar Jamaï'));
  await submit();
  await screen.findByText('55 min');
  await screen.findByText(/Carte indisponible/, {}, { timeout: 4000 });
  expect(screen.queryByText(/2000 m/)).toBeNull();
  await click(/Étape 1/);
  expect((await button(/Étape 1/)).getAttribute('aria-pressed')).toBe('true');
  await click('Modifier ma promenade');
  await button('Créer mon itinéraire');
  expect((screen.getByLabelText('1 h') as HTMLInputElement).checked).toBe(true);
  fireEvent.click(screen.getByLabelText('2 h'));
  await submit();
  await screen.findByText('75 min');
  await screen.findByText('2000 m');
  await screen.findByText('Découvrir le zellige.');
  const payloads = request.mock.calls
    .filter(([url]) => url === '/itineraries')
    .map(([, init]) => JSON.parse(String(init.body)));
  expect(payloads).toEqual(
    [1, 2].map((hours) => ({
      hours,
      departure: 'bab-mansour',
      day: '2026-12-23',
      start: '10:00',
      interests: ['artisanat'],
      required: ['dar-jamai'],
      speed: 4,
    })),
  );
});
it.each([
  [f.impossible, /Parcours impossible/],
  [f.interrupted, /Calcul interrompu/],
  [{ ...f.interrupted, reason: '' }, /Aucune solution/],
  [{ ...f.impossible, status: 'invalid' }, /Demande invalide/],
  [{ ...f.impossible, status: 'invalid_solution' }, /vérifié/],
  [{ ...f.impossible, status: 'unavailable' }, /Service de promenade/],
] as const)('explique %j et conserve le formulaire', async (data, message) => {
  itinerary.mockResolvedValueOnce(json(data));
  await plan();
  await submit();
  await waitFor(() => expect(screen.getByRole('alert').textContent).toMatch(message));
  expect((screen.getByLabelText('3 h') as HTMLInputElement).checked).toBe(true);
});
it('annule un calcul sans afficher sa réponse tardive', async () => {
  let finish!: (r: Response) => void;
  itinerary.mockImplementationOnce(
    () =>
      new Promise((resolve) => {
        finish = resolve;
      }),
  );
  await plan();
  await submit();
  await click('Annuler le calcul');
  await act(async () => finish(json(f.long)));
  expect(screen.queryByText('75 min')).toBeNull();
});

it('ouvre le catalogue filtré et conserve la recherche après consultation', async () => {
  render(<App />);
  await click('Artisanat');
  await click('Voir tout le catalogue');
  expect((await button('Artisanat')).getAttribute('aria-pressed')).toBe('true');
  expect(screen.queryByRole('button', { name: /monument Bab Mansour/i })).toBeNull();
  fireEvent.change(screen.getByRole('searchbox'), { target: { value: 'zellij' } });
  await click(/artisanat Zellige/i);
  await screen.findByRole('heading', { name: 'Zellige' });
  await click('Retour');
  expect(((await screen.findByRole('searchbox')) as HTMLInputElement).value).toBe('zellij');
  expect((await button('Artisanat')).getAttribute('aria-pressed')).toBe('true');
});
it('démarre une promenade depuis l’accueil sans demander de photo', async () => {
  render(<App />);
  await button('Personnaliser ma promenade');
  fireEvent.change(screen.getByLabelText('Point de départ'), { target: { value: 'dar-jamai' } });
  await click('Personnaliser ma promenade');
  expect((screen.getByLabelText('Départ') as HTMLSelectElement).value).toBe('dar-jamai');
  expect(recognize).not.toHaveBeenCalled();
});
it('permet de suspendre le panorama et de reprendre le mouvement', async () => {
  render(<App />);
  await click('Suspendre l’animation');
  expect(await button('Reprendre l’animation')).toBeTruthy();
  await click('Reprendre l’animation');
  expect(await button('Suspendre l’animation')).toBeTruthy();
});
