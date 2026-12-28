// Brightness of the LiDAR tiles only (base map, labels and markers keep their look).
// 100 = as delivered. Above that a gamma curve opens the dark parts without burning out the bright ones, and
// pure black turns dark grey; below 100 the picture is dimmed.
(function () {
    const NS = 'http://www.w3.org/2000/svg';
    let svg = null;

    // out = amplitude * in ^ exponent + offset, all in 0..1
    function curve(value, layerFactor) {
        const v = Math.max(0.2, value / 100 * (layerFactor || 1));
        if (Math.abs(v - 1) < 0.01) return null;
        if (v < 1) return { amplitude: v, exponent: 1, offset: 0 };
        const offset = Math.min(0.22, 0.14 * (v - 1));
        return { amplitude: 1 - offset, exponent: 1 / v, offset: offset };
    }

    // CSS value of the filter; the SVG filter behind it is made once per strength.
    function filter(value, layerFactor) {
        const c = curve(value, layerFactor);
        if (!c) return 'none';
        const id = 'terrain-tone-' + Math.round(c.exponent * 1000) + '-' + Math.round(c.amplitude * 1000);
        if (!document.getElementById(id)) {
            if (!svg) {
                svg = document.createElementNS(NS, 'svg');
                svg.setAttribute('style', 'position:absolute;width:0;height:0');
                document.body.appendChild(svg);
            }
            const f = document.createElementNS(NS, 'filter');
            f.id = id;
            for (const [k, v] of Object.entries({ x: 0, y: 0, width: 1, height: 1, 'color-interpolation-filters': 'sRGB' })) f.setAttribute(k, v);
            const t = f.appendChild(document.createElementNS(NS, 'feComponentTransfer'));
            for (const ch of ['R', 'G', 'B']) {
                const fn = t.appendChild(document.createElementNS(NS, 'feFunc' + ch));
                fn.setAttribute('type', 'gamma');
                for (const k in c) fn.setAttribute(k, c[k]);
            }
            svg.appendChild(f);
        }
        return `url(#${id})`;
    }

    window.terrainTone = { curve, filter };
})();
