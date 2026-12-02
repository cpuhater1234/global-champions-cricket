"""Opt-in React routes, leaving the canonical compiled bundle unchanged."""
import re
def install(root, bundle):
    def one(text, before, after):
        assert text.count(before) == 1, ('Rain React anchor changed', before)
        return text.replace(before, after)
    views = []
    for name in ('rain-views.cjs', 'rain-broadcast-view.cjs'):
        source = (root / 'research' / name).read_text()
        views.append(re.sub(r'^if\(typeof module!==.*$', '', source, flags=re.M))
    wiring = (root / 'runtime' / 'rain-react-routes.js').read_text()
    text = bundle.decode()
    anchor = 'const stageScreens = Object.freeze({'
    text = one(text, anchor, '\n'.join(views) + '\n' + wiring + '\n' + anchor + '\n    rainResult: RainResultScreen,\n    rainScorebook: RainScorebookScreen,\n    rainBroadcast: RainBroadcastScreen,')
    anchor = 'window.GCCV9 = Object.freeze({'
    text = one(text, anchor, anchor + '\n    rainResult: props => renderToStaticMarkup(React.createElement(RainResultScreen, props)),\n    rainScorebook: props => renderToStaticMarkup(React.createElement(RainScorebookScreen, props)),\n    rainBroadcast: props => renderToStaticMarkup(React.createElement(RainBroadcastScreen, props)),')
    assert '</script' not in text.lower()
    return text.encode()
