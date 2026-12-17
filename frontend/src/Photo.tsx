import { useEffect, useRef, useState } from 'react';
import { api, recognizedId } from './api';
import { Icon, useTask, Visual } from './ui';

export type Shot = { file: File; url: string };
type Props = {
  shot?: Shot;
  change: (shot?: Shot) => void;
  open: (id: string) => void;
  explore: () => void;
};
export function Photo({ shot, change, open, explore }: Props) {
  const [state, setState] = useState<
    'capture' | 'camera' | 'requesting' | 'reading' | 'analyzing' | 'uncertain' | 'recognitionError'
  >('capture');
  const [error, setError] = useState('');
  const input = useRef<HTMLInputElement>(null);
  const video = useRef<HTMLVideoElement>(null);
  const stream = useRef<MediaStream | null>(null);
  const task = useTask();
  function stop() {
    stream.current?.getTracks().forEach((track) => track.stop());
    stream.current = null;
  }
  useEffect(() => stop, []);
  function clear() {
    task.cancel();
    stop();
    setState('capture');
    setError('');
  }
  async function camera() {
    clear();
    const signal = task.start();
    setState('requesting');
    try {
      const media = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: 'environment' }, width: { ideal: 1920 } },
        audio: false,
      });
      if (signal.aborted) {
        media.getTracks().forEach((track) => track.stop());
        return;
      }
      stream.current = media;
      video.current!.srcObject = media;
      await video.current!.play();
      if (!signal.aborted) setState('camera');
    } catch (e) {
      if (!signal.aborted) {
        clear();
        setError(
          (e instanceof DOMException && e.name === 'NotAllowedError'
            ? 'Accès à la caméra refusé.'
            : 'Caméra indisponible.') + ' Choisissez une image sur votre appareil.',
        );
      }
    }
  }
  function capture() {
    const v = video.current!;
    const canvas = document.createElement('canvas');
    canvas.width = v.videoWidth;
    canvas.height = v.videoHeight;
    canvas.getContext('2d')!.drawImage(v, 0, 0);
    const signal = task.start();
    stop();
    setState('reading');
    canvas.toBlob(
      (blob) => {
        if (signal.aborted) return;
        if (blob) void select(new File([blob], 'meknes.jpg', { type: 'image/jpeg' }));
        else {
          clear();
          setError('Capture impossible. Choisissez une image.');
        }
      },
      'image/jpeg',
      0.9,
    );
  }
  async function select(file: File) {
    clear();
    change();
    const allowedMime = ['image/jpeg', 'image/png', 'image/webp'].includes(file.type);
    const allowedEmptyMime = !file.type && /\.(jpe?g|png|webp)$/i.test(file.name);
    if ((!allowedMime && !allowedEmptyMime) || !file.size)
      return setError('Choisissez une image JPEG, PNG ou WebP valide.');
    if (file.size > 5 * 1024 * 1024) return setError('La photo dépasse 5 Mio.');
    const signal = task.start();
    setState('reading');
    const url = URL.createObjectURL(file);
    const image = new Image();
    image.src = url;
    try {
      await image.decode();
      if (signal.aborted) {
        URL.revokeObjectURL(url);
        return;
      }
      if (image.naturalWidth * image.naturalHeight > 16000000)
        throw Error('La photo dépasse 16 mégapixels.');
      change({ file, url });
      setState('capture');
      return;
    } catch (e) {
      if (!signal.aborted) {
        setState('capture');
        setError(
          e instanceof DOMException
            ? 'Image illisible. Choisissez une autre photo.'
            : (e as Error).message,
        );
      }
    }
    URL.revokeObjectURL(url);
  }
  async function analyze() {
    if (!shot || state === 'analyzing') return;
    const signal = task.start();
    const body = new FormData();
    body.set('kind', 'monument');
    body.set('photo', shot.file);
    setState('analyzing');
    setError('');
    try {
      const response = await api('/recognitions', signal, body);
      if (signal.aborted) return;
      if (response.status === 'unavailable')
        throw Error('Le modèle visuel est indisponible. Réessayez ou explorez les monuments.');
      const id = recognizedId(response);
      if (id) open(id);
      else setState('uncertain');
    } catch (e) {
      if (!signal.aborted) {
        setState('recognitionError');
        setError((e as Error).message);
      }
    }
  }
  const action = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    if (shot || state === 'camera') action.current?.focus();
  }, [shot, state]);
  const filming = state === 'requesting' || state === 'camera';
  const busy = state === 'analyzing' || state === 'reading' || state === 'requesting';
  return (
    <section className="spread entry">
      <video hidden={!filming} ref={video} playsInline muted aria-label="Aperçu de la caméra" />
      {!filming && <Visual photo={shot?.url} />}
      <div className="copy">
        <div className="eyebrow">Meknès en photo</div>
        <h1 tabIndex={-1}>
          Quel monument <em>voyez-vous&nbsp;?</em>
        </h1>
        {!shot && !filming && (
          <p>
            Prenez une photo de la façade pour découvrir son histoire et préparer votre promenade.
          </p>
        )}
        <div role="status" className={busy ? 'busy' : ''}>
          {state === 'analyzing'
            ? 'Analyse en cours…'
            : state === 'reading'
              ? 'Vérification de la photo…'
              : state === 'requesting'
                ? 'Ouverture de la caméra…'
                : state === 'uncertain'
                  ? 'Nous n’avons pas pu identifier ce monument avec suffisamment de confiance. Essayez de photographier toute la façade.'
                  : ''}
        </div>
        {error && <p role="alert">{error}</p>}
        <div className="actions">
          {busy ? (
            <button onClick={clear}>Annuler</button>
          ) : filming ? (
            <>
              <button className="primary" ref={action} onClick={capture}>
                <Icon name="camera" />
                Capturer
              </button>
              <button onClick={clear}>Annuler</button>
            </>
          ) : (
            <>
              {shot && state !== 'uncertain' && (
                <button className="primary" ref={action} onClick={analyze}>
                  {state === 'recognitionError' ? 'Réessayer' : 'Analyser la photo'}
                  <Icon name="arrow" />
                </button>
              )}
              <button className={!shot || state === 'uncertain' ? 'primary' : ''} onClick={camera}>
                <Icon name="camera" />
                {shot ? 'Reprendre une photo' : 'Prendre une photo'}
              </button>
            </>
          )}
          <input
            hidden
            aria-label="Photo"
            ref={input}
            type="file"
            accept="image/jpeg,image/png,image/webp"
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) void select(file);
              e.target.value = '';
            }}
          />
          <button onClick={() => input.current?.click()}>
            <Icon name="image" />
            {shot ? 'Choisir une autre image' : 'Choisir une image'}
          </button>
          <small>JPEG, PNG ou WebP · 5 Mio et 16 Mpx max.</small>
          <button className="link explore" onClick={explore}>
            <Icon name="compass" />
            Explorer les monuments
            <Icon name="arrow" />
          </button>
        </div>
      </div>
    </section>
  );
}
