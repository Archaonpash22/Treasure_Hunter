// OpenStreetMap data drawn over the satellite picture: towns, peaks with height, rivers, lakes, roads, paths, borders.
// Vector tiles and fonts: OpenFreeMap (no key, OpenMapTiles schema), drawn by MapLibre GL, which is only
// loaded when the view is first chosen. Without WebGL two ready-made Esri label layers take its place.
(function () {
    const SRC = 'https://tiles.openfreemap.org/planet';
    const LIBS = ['https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.js',
                  'https://unpkg.com/@maplibre/maplibre-gl-leaflet@0.0.22/leaflet-maplibre-gl.js'];
    const CSS = 'https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.css';
    const ATTRIBUTION = '<a href="https://openfreemap.org">OpenFreeMap</a> © <a href="https://www.openmaptiles.org/">OpenMapTiles</a> Data © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>';

    const local = ['coalesce', ['get', 'name:latin'], ['get', 'name']];
    const german = ['coalesce', ['get', 'name:de'], local];
    // The name on the spot, with the German one below it where they differ (Sopron / Ödenburg).
    const both = ['case', ['==', german, local], local, ['concat', local, '\n', german]];
    const zoom = (...stops) => ['interpolate', ['linear'], ['zoom'], ...stops];
    const kind = (...names) => ['in', ['get', 'class'], ['literal', names]];
    const HALO = 'rgba(0,0,0,.85)';

    function line(id, layer, filter, minzoom, color, width, extra) {
        return { id, type: 'line', source: 'osm', 'source-layer': layer, minzoom, filter,
                 layout: { 'line-cap': 'round', 'line-join': 'round' },
                 paint: { 'line-color': color, 'line-width': width, ...extra } };
    }
    function label(id, layer, filter, minzoom, color, size, layout, font) {
        return { id, type: 'symbol', source: 'osm', 'source-layer': layer, minzoom, ...(filter ? { filter } : {}),
                 layout: { 'text-field': both, 'text-font': [font || 'Noto Sans Regular'], 'text-size': size,
                           'text-max-width': 8, ...layout },
                 paint: { 'text-color': color, 'text-halo-color': HALO, 'text-halo-width': 1.5 } };
    }

    // MapLibre's zoom is one lower than the map's (512 px tiles).
    const WATER = '#6cc4ff';
    const layers = [
        line('water-edge', 'water', ['!=', ['get', 'class'], 'ocean'], 8, WATER, 1, { 'line-opacity': .6 }),
        line('stream', 'waterway', kind('stream', 'ditch', 'drain'), 12, WATER, zoom(12, .6, 17, 2), { 'line-opacity': .7 }),
        line('river', 'waterway', kind('river', 'canal'), 6, WATER, zoom(6, .7, 12, 2, 17, 4), { 'line-opacity': .75 }),
        line('path', 'transportation', kind('path', 'track'), 13, '#ffe9b0', zoom(13, .6, 18, 2),
             { 'line-dasharray': [3, 2], 'line-opacity': .75 }),
        line('minor', 'transportation', kind('minor', 'service'), 12, '#ffffff', zoom(12, .5, 18, 3), { 'line-opacity': .55 }),
        line('road', 'transportation', kind('primary', 'secondary', 'tertiary'), 8, '#ffe08a', zoom(8, .6, 18, 4), { 'line-opacity': .7 }),
        line('motorway', 'transportation', kind('motorway', 'trunk'), 5, '#ffab4a', zoom(5, .7, 18, 5), { 'line-opacity': .8 }),
        line('rail', 'transportation', kind('rail'), 11, '#d0d0d0', zoom(11, .6, 18, 2), { 'line-dasharray': [6, 3], 'line-opacity': .7 }),
        line('region-border', 'boundary', ['all', ['==', ['get', 'admin_level'], 4], ['!=', ['get', 'maritime'], 1]], 5,
             '#ffffff', 1, { 'line-dasharray': [3, 3], 'line-opacity': .5 }),
        line('state-border', 'boundary', ['all', ['==', ['get', 'admin_level'], 2], ['!=', ['get', 'maritime'], 1]], 0,
             '#ffd94a', zoom(3, 1, 12, 2.5), { 'line-opacity': .85 }),

        // Labels: MapLibre gives the last ones precedence, so the towns come at the end.
        label('road-name', 'transportation_name', null, 13, '#fff3cf', 11,
              { 'symbol-placement': 'line', 'text-field': ['coalesce', ['get', 'name'], ['get', 'ref']] }),
        label('stream-name', 'waterway', ['==', ['geometry-type'], 'LineString'], 11, '#9fdcff', zoom(11, 11, 17, 14),
              { 'symbol-placement': 'line', 'symbol-spacing': 300, 'text-field': local, 'text-letter-spacing': .1 }, 'Noto Sans Italic'),
        label('river-name', 'waterway', kind('river', 'canal'), 7, '#9fdcff', zoom(7, 11, 14, 15),
              { 'symbol-placement': 'line', 'symbol-spacing': 350, 'text-field': local, 'text-letter-spacing': .15 }, 'Noto Sans Italic'),
        label('lake-line-name', 'water_name', ['==', ['geometry-type'], 'LineString'], 5, '#9fdcff', 14,
              { 'symbol-placement': 'line' }, 'Noto Sans Italic'),
        label('lake-name', 'water_name', ['==', ['geometry-type'], 'Point'], 2, '#9fdcff', zoom(3, 12, 14, 15), {}, 'Noto Sans Italic'),
        label('castle', 'poi', kind('castle', 'monument', 'museum', 'attraction'), 13, '#e9c3ff', 12,
              { 'text-field': ['concat', '◆ ', local] }),
        label('hamlet', 'place', kind('hamlet', 'suburb', 'quarter', 'neighbourhood', 'isolated_dwelling'), 11, '#e8e8e8', zoom(11, 11, 17, 14), {}),
        label('peak', 'mountain_peak', null, 9, '#ffcf9a', zoom(9, 11, 16, 14),
              { 'text-field': ['concat', '▲\n', local, ['case', ['has', 'ele'], ['concat', '\n', ['to-string', ['get', 'ele']], ' m'], '']],
                'symbol-sort-key': ['get', 'rank'] }),
        label('village', 'place', kind('village'), 9, '#ffffff', zoom(9, 11, 15, 16), {}),
        label('town', 'place', kind('town'), 6, '#ffffff', zoom(6, 11, 15, 20), {}, 'Noto Sans Bold'),
        label('city', 'place', kind('city'), 3, '#ffffff', zoom(3, 11, 7, 14, 14, 24), { 'symbol-sort-key': ['get', 'rank'] }, 'Noto Sans Bold'),
        label('region', 'place', kind('state', 'province'), 4, '#ffffff', 12, { 'text-transform': 'uppercase', 'text-letter-spacing': .15 }),
        label('country', 'place', kind('country'), 0, '#ffd94a', zoom(2, 11, 6, 18), { 'text-field': german }, 'Noto Sans Bold')
    ];
    layers.find(l => l.id === 'region').maxzoom = 8;
    layers.find(l => l.id === 'country').maxzoom = 8;

    // The switches of the map panel (ui/panels.py LABEL_GROUPS) and the layers they show.
    const GROUPS = {
        countries: ['country'],
        places: ['region', 'city', 'town', 'village', 'hamlet', 'castle'],
        peaks: ['peak'],
        water: ['water-edge', 'stream', 'river', 'stream-name', 'river-name', 'lake-line-name', 'lake-name'],
        roads: ['path', 'minor', 'road', 'motorway', 'rail', 'road-name'],
        borders: ['region-border', 'state-border']
    };
    let hidden = new Set();

    const STYLE = { version: 8, glyphs: 'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',
                    sources: { osm: { type: 'vector', url: SRC } }, layers };

    function hasWebGL() {
        try {
            const c = document.createElement('canvas');
            return !!(c.getContext('webgl2') || c.getContext('webgl'));
        } catch (e) { return false; }
    }
    function load(url) {
        return new Promise((ok, fail) => {
            const s = document.createElement('script');
            s.src = url; s.onload = ok; s.onerror = () => fail(new Error('nicht geladen: ' + url));
            document.head.appendChild(s);
        });
    }
    let libs = null;
    function loadLibs() {
        if (!libs) {
            const css = document.createElement('link');
            css.rel = 'stylesheet'; css.href = CSS;
            document.head.appendChild(css);
            libs = LIBS.reduce((p, u) => p.then(() => load(u)), Promise.resolve()).catch(e => { libs = null; throw e; });
        }
        return libs;
    }

    // A layer group: filled with the labels once the library is there.
    L.satelliteLabels = function (pane, log) {
        const group = L.layerGroup();
        let filled = false, gl = null;
        const esriLayers = {};
        const esri = () => {
            for (const name of ['World_Transportation', 'World_Boundaries_and_Places']) {
                esriLayers[name] = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Reference/' + name + '/MapServer/tile/{z}/{y}/{x}',
                            { pane, maxNativeZoom: 19, maxZoom: 20, attribution: 'Labels © Esri' });
            }
            apply();
        };
        // Shows or hides the groups; Esri's ready-made pictures only know roads and everything else.
        const apply = () => {
            if (gl) {
                const m = gl.getMaplibreMap();
                if (!m) return;
                const set = () => {
                    for (const g in GROUPS) for (const id of GROUPS[g]) {
                        m.setLayoutProperty(id, 'visibility', hidden.has(g) ? 'none' : 'visible');
                    }
                };
                if (m.getLayer('country')) set(); else m.once('styledata', set);
            }
            const show = { World_Transportation: !hidden.has('roads'),
                           World_Boundaries_and_Places: !(hidden.has('places') && hidden.has('countries')) };
            for (const name in esriLayers) {
                if (show[name]) group.addLayer(esriLayers[name]); else group.removeLayer(esriLayers[name]);
            }
        };
        group.setHiddenGroups = names => { hidden = new Set(names); apply(); };
        group.on('add', () => {
            if (filled) { apply(); return; }   // MapLibre starts anew each time the layer comes back
            filled = true;
            if (!hasWebGL()) { log('Beschriftung: kein WebGL, nehme Esri-Namen'); esri(); return; }
            loadLibs().then(() => {
                gl = L.maplibreGL({ style: STYLE, pane, interactive: false, attribution: ATTRIBUTION });
                group.addLayer(gl);
                apply();
            }).catch(e => { log('Beschriftung: ' + e.message + ', nehme Esri-Namen'); esri(); });
        });
        return group;
    };
    L.satelliteLabels.style = STYLE;
    L.satelliteLabels.groups = GROUPS;
})();
