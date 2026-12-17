import { Picture, caption } from './media';
import { useEffect, useRef } from 'react';
const paths = {
  gate: 'M3 21H21M4.5 21V4H19.5V21M8.5 21V14.5C6.8 12.6 7.4 8.2 12 6.8C16.6 8.2 17.2 12.6 15.5 14.5V21',
  route:
    'M7 19A2 2 0 1 1 3 19A2 2 0 1 1 7 19ZM9.5 19H12.5M15 18.7A2 2 0 0 0 15 15.3M12.5 15H9.5M7 14.7A2 2 0 0 1 7 11.3M9.5 11H12.5M14.8 11H16.2M18 11C18 11 21 8.1 21 6A3 3 0 1 0 15 6C15 8.1 18 11 18 11ZM18.9 6A.9 .9 0 1 1 17.1 6A.9 .9 0 1 1 18.9 6Z',
  camera:
    'M3 7h4l2-3h6l2 3h4a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V8a1 1 0 0 1 1-1ZM16 13a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z',
  image:
    'M5 3h14q2 0 2 2v14q0 2-2 2H5q-2 0-2-2V5q0-2 2-2ZM3 17l5-5 4 4 4-5 5 5M10 8a1.5 1.5 0 1 1-3 0 1.5 1.5 0 0 1 3 0Z',
  pin: 'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 0 1 16 0ZM15 10a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z',
  arrow: 'M4 12h16m-7-7 7 7-7 7',
  back: 'M20 12H4m7 7-7-7 7-7',
  compass: 'M22 12A10 10 0 1 1 2 12a10 10 0 1 1 20 0Zm-5-5-3 7-7 3 3-7Z',
};
export function Icon({ name }: { name: keyof typeof paths }) {
  return (
    <svg
      aria-hidden="true"
      width="22"
      height="22"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinejoin="round"
      strokeLinecap="round"
    >
      <path d={paths[name]} />
    </svg>
  );
}
export function Rosette() {
  return (
    <svg aria-hidden="true" className="rosette" viewBox="-24 -24 48 48">
      {Array.from({ length: 8 }, (_, i) => (
        <path
          key={i}
          transform={`rotate(${i * 45})`}
          fill="currentColor"
          d="M0-23 5-14 0-5-5-14Z"
        />
      ))}
      <circle r="3" fill="#935328" />
    </svg>
  );
}
export function useTask() {
  const active = useRef<AbortController | null>(null);
  function cancel() {
    active.current?.abort();
    active.current = null;
  }
  useEffect(() => cancel, []);
  return {
    cancel,
    start() {
      cancel();
      active.current = new AbortController();
      return active.current.signal;
    },
  };
}
export function focusTitle() {
  const title = Array.from(document.querySelectorAll<HTMLElement>('main h1')).find(
    (h) => !h.closest('[hidden]'),
  );
  title?.focus({ preventScroll: true });
  document.documentElement.scrollTop = 0;
}
export function Visual({ id, photo }: { id?: string; photo?: string }) {
  const key = id || 'facade';
  return (
    <figure className={photo ? 'preview' : ''}>
      {photo ? <img src={photo} alt="Votre photo" /> : <Picture id={key} priority />}
      {!id && !photo && <div className="frame" aria-hidden="true" />}
      {!photo && caption(key) && (
        <figcaption>
          <Icon name="pin" />
          {caption(key)}
        </figcaption>
      )}
    </figure>
  );
}
