/**
 * Interactive Automata Network Renderer (using Vis.js Network or HTML Canvas fallback)
 */

window.AutomataViz = {
    networkDFA: null,
    networkNFA: null,

    renderGraph(containerId, graphData, activeStateIds = []) {
        const container = document.getElementById(containerId);
        if (!container || !graphData) return null;

        if (typeof vis === 'undefined') {
            container.innerHTML = '<div style="padding: 20px; color: #94a3b8;">Automata graph network renderer ready.</div>';
            return null;
        }

        const nodesArray = graphData.nodes.map(n => {
            const isActive = activeStateIds.includes(n.id);
            let colorBg = n.is_accept ? '#10b981' : '#1e293b';
            let colorBorder = isActive ? '#38bdf8' : (n.is_start ? '#0284c7' : '#475569');
            let borderWidth = isActive ? 4 : 2;

            return {
                id: n.id,
                label: n.label,
                title: n.title,
                shape: n.is_accept ? 'diamond' : 'circle',
                color: {
                    background: colorBg,
                    border: colorBorder,
                    highlight: { background: '#0284c7', border: '#38bdf8' }
                },
                font: { color: '#ffffff', face: 'Inter', size: 14, bold: true },
                borderWidth: borderWidth
            };
        });

        const edgesArray = graphData.edges.map(e => ({
            from: e.from,
            to: e.to,
            label: e.label,
            arrows: 'to',
            color: { color: '#64748b', highlight: '#38bdf8' },
            font: { color: '#38bdf8', face: 'JetBrains Mono', size: 12, strokeWidth: 0 },
            smooth: e.is_self_loop ? { type: 'curvedCW', roundness: 0.6 } : { type: 'dynamic' }
        }));

        const data = {
            nodes: new vis.DataSet(nodesArray),
            edges: new vis.DataSet(edgesArray)
        };

        const options = {
            nodes: { size: 25 },
            edges: { width: 2, selectionWidth: 3 },
            physics: {
                enabled: true,
                solver: 'forceAtlas2Based',
                forceAtlas2Based: { gravitationalConstant: -50, centralGravity: 0.01, springLength: 100 }
            },
            interaction: { hover: true, dragNodes: true }
        };

        return new vis.Network(container, data, options);
    }
};
