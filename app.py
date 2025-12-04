import streamlit as st
from pyvis.network import Network

st.title("Codebase Oracle Explorer")
net = Network(height='600px', width='100%')
for func, deps in call_graph.items():
    net.add_node(func, label=func, color='lightblue')
    for dep in deps:
        net.add_edge(func, dep)

net.save_graph('graph.html')
st.components.v1.html(open('graph.html').read(), height=600)

# Click a node -> show code + ask questions
selected = st.selectbox("Select function", list(call_graph.keys()))
if selected:
    st.code(get_function_code(selected))
    question = st.text_input(f"Ask about {selected}")
    if question:
        st.write(ask(question))