import { useEffect, useRef, useState } from 'react';
import type { Map as LeafletMap, Marker } from 'leaflet';
import { api, type Route } from './api';

type Props = { route: Route; selected: number; onSelect: (i: number) => void };
export default function MapView({ route, selected, onSelect }: Props) {
  const container = useRef<HTMLDivElement>(null);
  const map = useRef<LeafletMap | null>(null);
  const markers = useRef(new Map<number, Marker>());
  const action = useRef(onSelect);
  action.current = onSelect;
  const [error, setError] = useState('');
  const [revision, retry] = useState(0);
  const [ready, setReady] = useState(false);
  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    let observer: ResizeObserver | undefined;
    async function load() {
      setError('');
      setReady(false);
      try {
        const [L] = await Promise.all([import('leaflet'), import('leaflet/dist/leaflet.css')]);
        if (signal.aborted) return;
        const view = L.map(container.current!, {
          zoomSnap: 0.1,
          scrollWheelZoom: false,
          zoomControl: false,
          zoomAnimation: false,
          fadeAnimation: false,
          markerZoomAnimation: false,
        });
        map.current = view;
        L.control.zoom({ zoomInTitle: 'Agrandir', zoomOutTitle: 'Réduire' }).addTo(view);
        view.attributionControl.addAttribution(
          '<a href="https://www.openstreetmap.org/copyright">© OpenStreetMap</a>',
        );
        const bounds = L.latLngBounds([]);
        if (route.geometry && route.geometry.length > 1) {
          const line = L.polyline(route.geometry, { color: '#244d32', weight: 5 }).addTo(view);
          bounds.extend(line.getBounds());
        }
        const positions = [route.departure_position, ...route.steps.map((step) => step.position)];
        positions.forEach((position, i) => {
          if (!position) return;
          bounds.extend(position);
          if (!markers.current.size) view.setView(position, 15);

          const title = i ? i + ' · ' + route.steps[i - 1].name : 'Départ';
          const marker = L.marker(position, {
            title,
            icon: L.divIcon({
              className: 'pin',
              html: String(i || 'D'),
              iconSize: [44, 44],
              iconAnchor: [22, 22],
            }),
          }).addTo(view);
          const element = marker.getElement()!;
          element.setAttribute('aria-label', title);
          element.onkeydown = (e) => {
            if (e.key === ' ' || e.key === 'Enter') {
              e.preventDefault();
              e.stopPropagation();
              action.current(i);
            }
          };
          marker.on('click', () => action.current(i));
          markers.current.set(i, marker);
        });
        if (!bounds.isValid()) throw Error();
        // Move only the labels. A leader points back to the original location.
        function arrange() {
          const occupied: { x: number; y: number }[] = [];
          const size = view.getSize();
          markers.current.forEach((marker) => {
            const point = view.latLngToContainerPoint(marker.getLatLng());
            const element = marker.getElement()!;
            let dx = 0,
              dy = 0;
            if (view.getBounds().contains(marker.getLatLng())) {
              search: for (let radius = 0; radius <= 160; radius += 8) {
                for (let angle = 0; angle < 2 * Math.PI; angle += Math.PI / 12) {
                  const x = Math.round(point.x + radius * Math.cos(angle)),
                    y = Math.round(point.y + radius * Math.sin(angle));
                  if (
                    x < 24 ||
                    y < 24 ||
                    x > size.x - 24 ||
                    y > size.y - 24 ||
                    (x < 80 && y < 128) ||
                    (y > size.y - 72 && x > size.x - 210)
                  )
                    continue;
                  if (occupied.some((p) => Math.abs(p.x - x) < 46 && Math.abs(p.y - y) < 46))
                    continue;
                  occupied.push({ x, y });
                  dx = x - point.x;
                  dy = y - point.y;
                  break search;
                }
              }
            }
            element.style.marginLeft = dx - 22 + 'px';
            element.style.marginTop = dy - 22 + 'px';
            element.style.setProperty('--length', Math.max(0, Math.hypot(dx, dy) - 21) + 'px');
            element.style.setProperty('--angle', Math.atan2(-dy, -dx) + 'rad');
          });
        }
        view.on('moveend', arrange);
        function fit() {
          view.invalidateSize();
          view.fitBounds(bounds, { padding: [36, 36], maxZoom: 17, animate: false });
          arrange();
        }
        fit();
        if (typeof ResizeObserver !== 'undefined') {
          observer = new ResizeObserver(fit);
          observer.observe(container.current!);
        }
        setReady(true);
        const data = await api('/map', signal);
        if (signal.aborted) return;
        if (!data.features?.length) throw Error();
        L.geoJSON(data, { style: { color: '#b1bba4', weight: 1.6 }, interactive: false })
          .addTo(view)
          .bringToBack();
      } catch {
        if (!signal.aborted) setError('Carte indisponible. Les étapes restent consultables.');
      }
    }
    void load();
    return () => {
      controller.abort();
      observer?.disconnect();
      map.current?.remove();
      map.current = null;
      markers.current.clear();
    };
  }, [route, revision]);
  useEffect(() => {
    if (!ready) return;
    markers.current.forEach((marker, i) => {
      marker.getElement()?.setAttribute('aria-pressed', String(selected === i));
      marker.setZIndexOffset(selected === i ? 1000 : 0);
      if (i === selected)
        map.current?.panInside(marker.getLatLng(), {
          padding: [52, 52],
          animate: !window.matchMedia?.('(prefers-reduced-motion: reduce)').matches,
        });
    });
  }, [selected, ready]);
  return (
    <>
      <div
        className="map"
        role="region"
        aria-label="Carte piétonne de Meknès"
        ref={container}
        hidden={!!error && !ready}
      />
      {!ready && !error && <p role="status">Chargement de la carte…</p>}
      {(!route.geometry || route.geometry.length < 2) && <p>Tracé indisponible.</p>}
      {error && (
        <>
          <p className="notice" role="status">
            {error}
          </p>
          <button onClick={() => retry((n) => n + 1)}>Recharger la carte</button>
        </>
      )}
    </>
  );
}
