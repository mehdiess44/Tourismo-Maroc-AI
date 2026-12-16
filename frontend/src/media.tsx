import { useState } from 'react';

type Credit = [caption: string, author: string, file: string, license?: '3.0' | 'public' | 'by2'];
const photos: Record<string, Credit> = {
  'bab-mansour': ['Bab Mansour', 'Daemon11', 'Bab-mansour.jpg'],
  facade: ['Façade de Bab Mansour', 'Imtkkan', 'Bab_mansour_laalaj_meknes.jpg'],
  'dar-jamai': ['Palais Dar Jamaï', 'Robert Prazeres', 'Dar_jamai_DSCF5529.jpg'],
  'heri-es-souani': [
    'Arches de Héri es-Souani',
    'Josep Renalias',
    'Meknès_-_Graners_de_Mulay_Ismail.JPG',
    '3.0',
  ],
  'bab-el-khemis': ['Bab El Khemis', 'Cesar.mx22', 'Bab_el_Khemis_Meknes.jpg'],
  'bou-inania': ['Médersa Bou Inania', 'Fabos', 'Meknes_Medersa_Bou_Inania.jpg', 'public'],
  'moulay-ismail': [
    'Mausolée de Moulay Ismaïl',
    'Bernard Gagnon',
    'Mausoleum_of_Moulay_Ismail.jpg',
    '3.0',
  ],
  agdal: ['Bassin de l’Agdal', 'Robert Prazeres', 'Meknes_sahrij_IMG_1483_-_cropped.jpg'],
  qara: ['Prison de Qara', 'Charchay', 'Prison_Qara_Meknes.jpg'],
  poterie: ['Poteries du Maroc', 'Jafri Ali', 'Tajines_in_a_pottery_shop_in_Morocco.jpg'],
  tapis: ['Tapis à Ouarzazate', 'Csakeba', 'Rugs_in_Ouarzazate.jpg'],
  babouches: [
    'Babouches à Marrakech',
    'I.Barrios & J.Ligero',
    'Babuchas_02_--_2014_--_Marrakech,_Marruecos.jpg',
    '3.0',
  ],
  zellige: ['Zellige à Meknès', 'Ian Cochrane', 'Meknes_DSC03660_Morocco_(15276103936).jpg', 'by2'],
};
// Intrinsic widths of the large WebP variants. Other images are 960 px wide.
const widths: Record<string, number> = {
  'bab-mansour': 1200,
  facade: 1199,
  'heri-es-souani': 600,
  'moulay-ismail': 1440,
  agdal: 1440,
  poterie: 1440,
};
export const caption = (id: string) => photos[id]?.[0];
const images = import.meta.glob<string>('./assets/media/*.webp', {
  eager: true,
  query: '?url',
  import: 'default',
});
export function Picture({
  id,
  small = false,
  priority = false,
  decorative = false,
}: {
  id: string;
  small?: boolean;
  priority?: boolean;
  decorative?: boolean;
}) {
  const [failed, setFailed] = useState('');
  const url = (suffix: string) => images['./assets/media/' + id + suffix + '.webp'];
  if (!caption(id) || failed === id || !url(''))
    return <span className="tileFallback" aria-hidden="true" />;
  return (
    <img
      alt={decorative ? '' : caption(id)}
      src={url(small ? '-small' : '')}
      srcSet={
        small || priority
          ? undefined
          : url('-small') + ' 560w, ' + url('') + ' ' + (widths[id] ?? 960) + 'w'
      }
      sizes={small || priority ? undefined : '(max-width: 46rem) 100vw, 55vw'}
      loading={priority ? 'eager' : 'lazy'}
      fetchPriority={priority ? 'high' : 'auto'}
      onError={() => setFailed(id)}
    />
  );
}
export function Credits() {
  return (
    <details className="credits">
      <summary>Crédits photographiques</summary>
      <p>
        Wikimedia Commons · Photos recadrées, couleurs harmonisées. Chaque adaptation conserve la
        licence de sa source.
      </p>
      {Object.entries(photos).map(([id, [title, author, file, license]]) => (
        <div key={id}>
          <a
            href={'https://commons.wikimedia.org/wiki/File:' + file}
            target="_blank"
            rel="noreferrer"
          >
            {title} · {author}
          </a>
          {license === 'public' ? (
            'Domaine public'
          ) : (
            <a
              href={
                'https://creativecommons.org/licenses/' +
                (license === 'by2' ? 'by/2.0' : 'by-sa/' + (license || '4.0')) +
                '/'
              }
              target="_blank"
              rel="noreferrer"
            >
              {license === 'by2' ? 'CC BY 2.0' : 'CC BY-SA ' + (license || '4.0')}
            </a>
          )}
        </div>
      ))}
    </details>
  );
}
