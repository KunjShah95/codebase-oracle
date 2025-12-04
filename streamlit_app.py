import streamlit as st
from swarm.orchestrator import SwarmOrchestrator
from swarm.models import Task
import plotly.graph_objects as go
import plotly.express as px
from streamlit_agraph import agraph, Node, Edge, Config
import os
import tempfile

def main():
    st.set_page_config(
        page_title="Codebase Swarm",
        page_icon="🐝",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
        <style>
        .main-header {
            font-size: 3rem;
            font-weight: bold;
            background: linear-gradient(45deg, #1f77b4, #ff7f0e);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .metric-card {
            background: #f0f2f6;
            padding: 1rem;
            border-radius: 0.5rem;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown('<h1 style="text-align: center;" class="main-header">🐝 Codebase Swarm</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.2em;">Multi-Agent Code Analysis System</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        target = st.text_input("📁 Target Path", value="examples/sample_project")
        
        analysis_mode = st.select_slider(
            "Analysis Depth",
            options=["Quick", "Standard", "Deep", "Paranoid"],
            value="Standard"
        )
        
        agents = st.multiselect(
            "Select Agents",
            ["🔒 Security", "⚡ Performance", "🧪 Testing", "🏗️ Architecture", "🔧 Refactorer"],
            default=["🔒 Security", "⚡ Performance", "🧪 Testing", "🏗️ Architecture"]
        )
        
        if st.button("🚀 Run Analysis", type="primary", use_container_width=True):
            st.session_state.run_analysis = True
    
    # Main area
    if hasattr(st.session_state, 'run_analysis') and st.session_state.run_analysis:
        run_full_analysis(target, analysis_mode, agents)

def run_full_analysis(target, mode, agents):
    with st.spinner("🐝 Swarm agents are analyzing your codebase..."):
        orchestrator = SwarmOrchestrator()
        task = Task(description=f"{mode} analysis", target=target)
        result = orchestrator.solve(task)
    
    st.success("✅ Analysis complete!")
    
    # Dashboard tabs
    tabs = st.tabs(["📊 Dashboard", "🔒 Security", "⚡ Performance", "🧪 Testing", "🏗️ Architecture", "🔧 Fixes"])
    
    with tabs[0]:
        display_dashboard(result)
    
    with tabs[1]:
        display_security(result['security'])
    
    with tabs[2]:
        display_performance(result['performance'])
    
    with tabs[3]:
        display_testing(result['testing'])
    
    with tabs[4]:
        display_architecture(result['architecture'])
    
    with tabs[5]:
        display_fixes(result['fixes'])
    
    # Download section
    st.sidebar.markdown("---")
    st.sidebar.download_button(
        "📥 Download Full Report",
        result['report'],
        file_name="swarm_report.md",
        mime="text/markdown",
        use_container_width=True
    )
    
    if result['fixes'].get('patch'):
        st.sidebar.download_button(
            "📥 Download Patch",
            result['fixes']['patch'],
            file_name="fixes.patch",
            mime="text/plain",
            use_container_width=True
        )

def display_dashboard(result):
    st.header("📊 Executive Dashboard")
    
    # Risk gauges
    col1, col2, col3 = st.columns(3)
    
    with col1:
        security_risk = result['security'].get('risk_score', 0)
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=security_risk,
            title={'text': "Security Risk"},
            gauge={'axis': {'range': [None, 10]},
                   'bar': {'color': "#ff6b6b"},
                   'steps': [{'range': [0, 3], 'color': "#6bcf7f"},
                            {'range': [3, 7], 'color': "#ffd93d"},
                            {'range': [7, 10], 'color': "#ff6b6b"}]}
        ))
        st.plotly_chart(fig, use_container_width=True, key="security_gauge")
    
    with col2:
        perf_risk = result['performance'].get('risk_score', 0)
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=perf_risk,
            title={'text': "Performance Risk"},
            gauge={'axis': {'range': [None, 10]},
                   'bar': {'color': "#ffd93d"},
                   'steps': [{'range': [0, 3], 'color': "#6bcf7f"},
                            {'range': [3, 7], 'color': "#ffd93d"},
                            {'range': [7, 10], 'color': "#ff6b6b"}]}
        ))
        st.plotly_chart(fig, use_container_width=True, key="performance_gauge")
    
    with col3:
        coverage = result['testing'].get('coverage', {}).get('coverage_percentage', 0)
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=coverage,
            title={'text': "Test Coverage"},
            gauge={'axis': {'range': [None, 100]},
                   'bar': {'color': "#1f77b4"},
                   'steps': [{'range': [0, 50], 'color': "#ff6b6b"},
                            {'range': [50, 80], 'color': "#ffd93d"},
                            {'range': [80, 100], 'color': "#6bcf7f"}]}
        ))
        st.plotly_chart(fig, use_container_width=True, key="coverage_gauge")
    
    # Issue distribution
    st.subheader("📊 Issue Distribution")
    
    categories = ['Security', 'Performance', 'Testing']
    counts = [
        len(result['security'].get('vulnerabilities', [])),
        len(result['performance'].get('bottlenecks', [])),
        len(result['testing'].get('test_gaps', []))
    ]
    
    fig = px.bar(x=categories, y=counts, title="Issues by Category")
    st.plotly_chart(fig, key="issues_by_category")

def display_security(security_result):
    st.header("🔒 Security Analysis")
    
    vulns = security_result.get('vulnerabilities', [])
    
    if not vulns:
        st.success("✅ No vulnerabilities found!")
        return
    
    # Severity distribution
    severity_counts = {}
    for vuln in vulns:
        severity = vuln['severity']
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
    
    fig = px.pie(
        values=list(severity_counts.values()),
        names=list(severity_counts.keys()),
        title="Vulnerability Severity Distribution",
        color_discrete_map={
            'critical': '#ff6b6b',
            'high': '#ffd93d',
            'medium': '#6bcf7f',
            'low': '#4ecdc4'
        }
    )
    st.plotly_chart(fig, key="severity_distribution")
    
    # Vulnerability list
    st.subheader("🚨 Vulnerabilities")
    
    for idx, vuln in enumerate(vulns):
        severity_color = {
            'critical': '#ff6b6b',
            'high': '#ffd93d',
            'medium': '#6bcf7f',
            'low': '#4ecdc4'
        }.get(vuln['severity'], '#ffffff')
        
        st.markdown(
            f"""
            <div style="border-left: 5px solid {severity_color}; padding: 1rem; margin: 0.5rem 0; background: #f0f2f6;">
                <strong>{vuln['type']}</strong> (CWE: {vuln['cwe']})<br>
                <small>File: {vuln.get('file', 'unknown')}:{vuln['line']}</small><br>
                <code>{vuln['code'][:100]}...</code><br>
                <em>{vuln['explanation']}</em>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        if st.button(f"View Exploit", key=f"exploit_{idx}_{vuln['line']}"):
            st.code(vuln.get('exploit', {}).get('proof_of_concept', 'No exploit available'))

def display_performance(performance_result):
    st.header("⚡ Performance Analysis")
    
    bottlenecks = performance_result.get('bottlenecks', [])
    
    if not bottlenecks:
        st.success("✅ No bottlenecks found!")
        return
    
    # Bottleneck types
    bottleneck_types = {}
    for bottleneck in bottlenecks:
        b_type = bottleneck['type']
        bottleneck_types[b_type] = bottleneck_types.get(b_type, 0) + 1
    
    fig = px.bar(
        x=list(bottleneck_types.keys()),
        y=list(bottleneck_types.values()),
        title="Bottleneck Types",
        labels={'x': 'Type', 'y': 'Count'}
    )
    st.plotly_chart(fig, key="bottleneck_types")
    
    # Bottleneck list
    st.subheader("🔍 Bottlenecks")
    
    for bottleneck in bottlenecks:
        with st.expander(f"{bottleneck['type']} (Severity: {bottleneck['severity']})"):
            st.write(f"**Line:** {bottleneck['line']}")
            st.write(f"**File:** {bottleneck.get('file', 'unknown')}")
            st.code(bottleneck['code'])
            st.write(f"**Impact:** {bottleneck['impact']}")
            st.write(f"**Recommendation:** {bottleneck['recommendation']}")

def display_testing(testing_result):
    st.header("🧪 Testing Analysis")
    
    coverage = testing_result.get('coverage', {})
    
    # Coverage gauge
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=coverage.get('coverage_percentage', 0),
        title={'text': "Test Coverage"},
        gauge={'axis': {'range': [None, 100]},
               'bar': {'color': "#1f77b4"},
               'steps': [{'range': [0, 50], 'color': "#ff6b6b"},
                        {'range': [50, 80], 'color': "#ffd93d"},
                        {'range': [80, 100], 'color': "#6bcf7f"}]}
    ))
    st.plotly_chart(fig, key="testing_coverage_gauge")
    
    # Coverage details
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Lines", coverage.get('total_lines', 0))
    with col2:
        st.metric("Testable Lines", coverage.get('testable_lines', 0))
    with col3:
        st.metric("Test Lines", coverage.get('test_lines', 0))
    
    # Test gaps
    test_gaps = testing_result.get('test_gaps', [])
    if test_gaps:
        st.subheader("🕳️ Test Gaps")
        for gap in test_gaps:
            st.warning(f"• {gap['description']}")

def display_architecture(architecture_result):
    st.header("🏗️ Architecture Overview")
    
    # Metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Functions", len(architecture_result.get('functions', [])))
    with col2:
        st.metric("Classes", len(architecture_result.get('classes', [])))
    with col3:
        st.metric("Critical Paths", len(architecture_result.get('critical_paths', [])))
    
    # Interactive call graph
    st.subheader("🕸️ Call Graph")
    
    if architecture_result.get('dependencies'):
        node_ids = set()  # Track unique node IDs
        nodes = []
        edges = []
        
        for func, deps in architecture_result['dependencies'].items():
            # Only add node if not already added
            if func not in node_ids:
                nodes.append(Node(
                    id=func,
                    label=func,
                    size=40,
                    color="#1f77b4",
                    font={'color': '#ffffff', 'size': 16, 'face': 'Arial', 'bold': True},
                    shape="dot",
                    borderWidth=3,
                    borderWidthSelected=5
                ))
                node_ids.add(func)

            for dep in deps:
                # Only add dependency node if not already added
                if dep not in node_ids:
                    nodes.append(Node(
                        id=dep,
                        label=dep,
                        size=30,
                        color="#ff7f0e",
                        font={'color': '#ffffff', 'size': 14, 'face': 'Arial', 'bold': True},
                        shape="dot",
                        borderWidth=2,
                        borderWidthSelected=4
                    ))
                    node_ids.add(dep)
                edges.append(Edge(
                    source=func,
                    target=dep,
                    color="#888888",
                    width=3,
                    arrows={'to': {'enabled': True, 'scaleFactor': 0.8}}
                ))
        
        # Enhanced config for better visibility and centering
        config = Config(
            width=1000,
            height=600,
            directed=True,
            physics=True,
            hierarchical=False,
            nodeHighlightBehavior=True,
            highlightColor="#F7A7A6",
            collapsible=False,
            node={'labelProperty': 'label'},
            link={'labelProperty': 'label', 'renderLabel': False}
        )
        
        # Container with border and centered graph
        st.markdown("""
            <style>
            .graph-container {
                border: 2px solid #e0e0e0;
                border-radius: 10px;
                padding: 20px;
                background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
                margin: 10px 0;
                display: flex;
                justify-content: center;
                align-items: center;
            }
            </style>
        """, unsafe_allow_html=True)
        
        # Center the graph using columns
        col1, col2, col3 = st.columns([1, 6, 1])
        with col2:
            st.markdown('<div class="graph-container">', unsafe_allow_html=True)
            agraph(nodes=nodes, edges=edges, config=config)
            st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("No dependency graph available. Run analysis to generate the call graph.")

def display_fixes(fixes_result):
    st.header("🔧 Generated Fixes")
    
    fixes = fixes_result.get('fixes', [])
    
    if not fixes:
        st.info("No fixes needed!")
        return
    
    st.success(f"Generated {len(fixes)} fixes")
    
    for fix in fixes:
        with st.expander(f"{fix.get('issue', 'Unknown Issue')}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("❌ Before")
                st.code(fix.get('vulnerable_code', 'N/A'))
            
            with col2:
                st.subheader("✅ After")
                st.code(fix.get('fixed_code', 'N/A'))
            
            st.info(f"**Explanation:** {fix.get('explanation', 'No explanation')}")

if __name__ == '__main__':
    main()
