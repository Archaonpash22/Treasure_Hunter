// Registered archaeological sites of whole countries (monuments.py) as red areas; a click tells what is there.
// monumentAreas(map, pane, urlOf, onError) -> { show(codes), hitsAt(latlng), popupHtml(hits) }
(function () {
    const STYLE = { color: '#e0463c', weight: 2, opacity: 0.95, fillColor: '#e0463c', fillOpacity: 0.28, interactive: false };
    const LANGUAGE = { HR: 'hr', SI: 'sl' };
    const SOURCE = { HR: 'Ministerstvo kulture i medija RH', SI: 'eVRD, Ministrstvo za kulturo RS (CC BY 4.0)' };

    const esc = s => String(s || '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

    // Even-odd rule over all rings, so holes count as outside.
    function inside(lng, lat, rings) {
        let hit = false;
        for (const ring of rings) {
            for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
                const [xi, yi] = ring[i], [xj, yj] = ring[j];
                if ((yi > lat) !== (yj > lat) && lng < (xj - xi) * (lat - yi) / (yj - yi) + xi) hit = !hit;
            }
        }
        return hit;
    }

    window.monumentAreas = function (map, pane, urlOf, onError) {
        const loaded = {};      // code -> { layer, items: [{ props, polygons, box, area }] }
        const loading = {};
        let wanted = [];
        const renderer = L.canvas({ pane: pane, padding: 0.3 });

        function build(code, data) {
            const items = data.features.map(f => {
                const polygons = f.geometry.type === 'MultiPolygon' ? f.geometry.coordinates : [f.geometry.coordinates];
                const box = [Infinity, Infinity, -Infinity, -Infinity];
                for (const poly of polygons) for (const [x, y] of poly[0]) {
                    box[0] = Math.min(box[0], x); box[1] = Math.min(box[1], y); box[2] = Math.max(box[2], x); box[3] = Math.max(box[3], y);
                }
                return { props: f.properties, polygons: polygons, box: box, code: code };
            });
            return { layer: L.layerGroup([], { attribution: 'Bodendenkmäler &copy; ' + SOURCE[code] }), items: items };
        }

        function apply() {
            for (const code in loaded) {
                const on = wanted.includes(code), shown = map.hasLayer(loaded[code].layer);
                if (on && !shown) loaded[code].layer.addTo(map);
                if (!on && shown) map.removeLayer(loaded[code].layer);
            }
            fill();
        }

        // Only areas in and around the view are on the map: Leaflet recomputes every one of them on each move.
        function fill() {
            const b = map.getBounds().pad(0.4);
            for (const code of wanted) {
                if (!loaded[code]) continue;
                const { layer, items } = loaded[code];
                for (const it of items) {
                    const near = it.box[0] < b.getEast() && it.box[2] > b.getWest() && it.box[1] < b.getNorth() && it.box[3] > b.getSouth();
                    if (near && !it.area) {
                        it.area = L.polygon(L.GeoJSON.coordsToLatLngs(it.polygons, 2), { ...STYLE, renderer: renderer, pane: pane });
                        layer.addLayer(it.area);
                    } else if (!near && it.area) {
                        layer.removeLayer(it.area);
                        it.area = null;
                    }
                }
            }
        }
        map.on('moveend', fill);

        async function load(code) {
            if (loaded[code] || loading[code]) return;
            loading[code] = true;
            try {
                const r = await fetch(urlOf(code));
                if (!r.ok) throw new Error(await r.text());
                loaded[code] = build(code, await r.json());
                apply();
            } catch (e) {
                if (wanted.includes(code)) onError(code, e);
            } finally {
                delete loading[code];
            }
        }

        return {
            show(codes) { wanted = codes; apply(); codes.forEach(load); },
            // Areas under the point; a margin of a few pixels keeps tiny sites clickable when zoomed out.
            hitsAt(latlng) {
                const p = map.latLngToContainerPoint(latlng);
                const a = map.containerPointToLatLng(p.add([-6, 6])), b = map.containerPointToLatLng(p.add([6, -6]));
                const near = [], exact = [];
                for (const code of wanted) for (const it of (loaded[code] ? loaded[code].items : [])) {
                    if (it.box[0] > b.lng || it.box[2] < a.lng || it.box[1] > b.lat || it.box[3] < a.lat) continue;
                    if (it.polygons.some(rings => inside(latlng.lng, latlng.lat, rings))) exact.push(it);
                    else if (it.box[2] - it.box[0] < b.lng - a.lng && it.box[3] - it.box[1] < b.lat - a.lat) near.push(it);
                }
                return (exact.length ? exact : near).slice(0, 5);
            },
            popupHtml(hits) {
                return hits.map(({ props: p, code }) => {
                    const facts = [p.kind, p.dating].filter(Boolean).map(esc).join(' · ');
                    const words = [p.name, p.kind, p.dating, p.text].filter(Boolean).join('\n').slice(0, 1800);
                    const translate = `https://translate.google.com/?sl=${LANGUAGE[code]}&tl=de&op=translate&text=${encodeURIComponent(words)}`;
                    return `<b>${esc(p.name || 'Bodendenkmal')}</b>` + (facts ? `<br>${facts}` : '') +
                        `<br><span style="color:#9198a1">${[p.place, p.number && 'Nr. ' + p.number, p.status].filter(Boolean).map(esc).join(' · ')}</span>` +
                        (p.text ? `<div style="margin-top:5px;max-height:190px;overflow-y:auto">${esc(p.text)}</div>` : '') +
                        `<div style="margin-top:5px"><a href="${esc(translate)}" target="_blank">Auf Deutsch übersetzen</a>` +
                        (/^https:\/\//.test(p.link || '') ? ` · <a href="${esc(p.link)}" target="_blank">Schutzregeln</a>` : '') + '</div>';
                }).join('<hr>');
            }
        };
    };
})();
