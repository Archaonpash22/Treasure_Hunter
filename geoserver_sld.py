"""A hillshade style for GeoServers that only offer coloured heights (standard WMS parameter SLD_BODY)."""


def hillshade(layer, relief=8, low=-60, high=1400):
    """'extraParams' of a WMS layer: relief shading, transparent where the heights lie below `low` (no data)."""
    ramp = ''.join(f'<ColorMapEntry color="#ffffff" quantity="{q}" opacity="{o}"/>'
                   for q, o in ((low - 940, 0), (low, 0), (low + 10, 1), (high, 1)))
    ramp = f'<ColorMap type="ramp">{ramp}</ColorMap>'

    def style(inner, option=''):
        return (f'<FeatureTypeStyle><Rule><RasterSymbolizer>{inner}</RasterSymbolizer></Rule>{option}'
                '</FeatureTypeStyle>')

    shaded = style(f'{ramp}<ShadedRelief><BrightnessOnly>false</BrightnessOnly>'
                   f'<ReliefFactor>{relief}</ReliefFactor></ShadedRelief>')
    # The shading alone paints missing heights black; the second pass cuts them out again.
    mask = style(ramp, '<VendorOption name="composite">destination-in</VendorOption>')
    sld = ('<StyledLayerDescriptor version="1.0.0" xmlns="http://www.opengis.net/sld"><NamedLayer>'
           f'<Name>{layer}</Name><UserStyle>{shaded}{mask}</UserStyle></NamedLayer></StyledLayerDescriptor>')
    return {'INTERPOLATIONS': 'bicubic', 'SLD_BODY': sld}
