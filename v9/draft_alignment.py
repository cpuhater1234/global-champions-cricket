"""Shared rendered-text checks for the Draft Room browser journeys."""


def assert_draft_text_alignment(scroller, width):
    failures = scroller.evaluate("""scroller => {
        const labels = scroller.querySelectorAll('.gccDraftColumnLabels > span');
        const columns = [
            {label: labels[0], selector: '.gccuiPlayerName', edge: 'left'},
            {label: labels[1], selector: '.gccuiPlayerRole', edge: 'center'},
            {label: labels[2], selector: '.gccuiPlayerOverall > strong', edge: 'center'},
        ];
        const rows = [...scroller.querySelectorAll('article.gccuiPlayer')];
        const tolerance = 1.5; // CSS pixels, allowing fractional text layout.
        const failures = [];

        function textPositions(element, edge) {
            if (!element) return [];
            // Measure text fragments so padding, icons and age labels cannot mask drift.
            const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
            const range = document.createRange();
            const positions = [];
            for (let node = walker.nextNode(); node; node = walker.nextNode()) {
                if (!node.textContent.trim()) continue;
                range.selectNodeContents(node);
                for (const rect of range.getClientRects()) {
                    if (rect.width > 0 && rect.height > 0) {
                        positions.push(edge === 'left' ? rect.left : rect.left + rect.width / 2);
                    }
                }
            }
            return positions;
        }

        if (labels.length !== 3 || !rows.length) return ['Missing headings or player rows'];
        for (const {label, selector, edge} of columns) {
            // On compact layouts the role is metadata beneath the player's name.
            if (label === labels[1] && getComputedStyle(label).display === 'none') continue;
            const [expected] = textPositions(label, edge);
            if (expected === undefined) {
                failures.push({column: label.textContent, issue: 'heading has no rendered text'});
                continue;
            }
            for (const row of rows) {
                const actual = textPositions(row.querySelector(selector), edge);
                if (!actual.length || actual.some(position => Math.abs(position - expected) > tolerance)) {
                    failures.push({column: label.textContent, player: row.dataset.key, expected, actual});
                    if (failures.length === 6) return failures;
                }
            }
        }
        return failures;
    }""")
    assert not failures, (width, failures)
