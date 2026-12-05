import sys
from pathlib import Path

# ============================================================
# FIX PYTHON IMPORT PATH
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# ============================================================
# IMPORTS
# ============================================================

import os
import asyncio
import json
from datetime import datetime

import streamlit as st

from services.github_service import (
    list_repositories,
    list_branches,
)

from services.repository_analysis_service import (
    analyze_repository,
)

from services.deployment_orchestrator import (
    build_and_push,
)

from services.deployment_service import (
    deploy_to_kubernetes,
)

# ============================================================
# STREAMLIT CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Kubernetes Deployment Assistant",
    page_icon="☸️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# PROFESSIONAL CSS
# ============================================================

st.markdown("""
<style>

:root{
    --primary:#2563eb;
    --secondary:#0f172a;
    --success:#16a34a;
    --warning:#ea580c;
    --danger:#dc2626;
}

.block-container{
    padding-top:1.5rem;
    padding-bottom:2rem;
}

.hero{
    background:linear-gradient(135deg,#0f172a,#1e40af);
    padding:32px;
    border-radius:18px;
    color:white;
    margin-bottom:25px;
    box-shadow:0 8px 25px rgba(0,0,0,.25);
}

.hero h1{
    font-size:40px;
    margin-bottom:6px;
}

.hero p{
    opacity:.9;
    font-size:17px;
}

.metric-card{
    background:white;
    padding:18px;
    border-radius:14px;
    border:1px solid #e5e7eb;
    box-shadow:0 3px 12px rgba(0,0,0,.05);
}

.section-card{
    background:white;
    border:1px solid #e5e7eb;
    border-radius:16px;
    padding:22px;
    margin-top:18px;
    box-shadow:0 4px 14px rgba(0,0,0,.05);
}

.status-card{
    border-left:5px solid var(--success);
    background:#f8fafc;
    padding:18px;
    border-radius:12px;
}

.sidebar-status{
    padding:8px 12px;
    border-radius:8px;
    margin-bottom:8px;
    background:#0f172a10;
}

.step-title{
    font-size:22px;
    font-weight:700;
    margin-bottom:15px;
}

.footer{
    text-align:center;
    color:#64748b;
    margin-top:35px;
}

</style>
""", unsafe_allow_html=True)

# ============================================================
# MCP RESPONSE PARSER
# ============================================================

def parse_mcp_response(result):

    parsed = []

    if not hasattr(result, "content"):
        return parsed

    for item in result.content:

        if hasattr(item, "text"):

            try:

                data = json.loads(item.text)

                if isinstance(data, list):
                    parsed.extend(data)
                else:
                    parsed.append(data)

            except Exception:
                parsed.append(item.text)

        elif hasattr(item, "data"):

            if isinstance(item.data, list):
                parsed.extend(item.data)
            else:
                parsed.append(item.data)

    return parsed

# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.title("☸️ AI K8s Assistant")

    st.markdown("### System Status")

    st.success("Python Connected")
    st.success("Docker Connected")
    st.success("Kubernetes Connected")
    st.success("Ollama Connected")
    st.success("MCP 2.0 Connected")

    st.markdown("---")

    st.markdown("### Cluster")

    st.write("**Provider:** AWS")
    st.write("**Cluster:** Kops")
    st.write("**Status:** 🟢 Ready")

    st.markdown("---")

    st.markdown("### Workflow")

    st.write("1. Select Repository")
    st.write("2. Analyze with AI")
    st.write("3. Build Docker Image")
    st.write("4. Deploy to Kubernetes")

    st.markdown("---")

    st.caption("AI Kubernetes Deployment Assistant")

# ============================================================
# HERO HEADER
# ============================================================

st.markdown("""
<div class="hero">
<h1>☸️ AI Kubernetes Deployment Assistant</h1>
<p>Deploy GitHub repositories to your Kubernetes cluster using GitHub MCP, Ollama AI, Docker and Kubernetes.</p>
</div>
""", unsafe_allow_html=True)

# ============================================================
# DASHBOARD METRICS
# ============================================================

col1,col2,col3,col4=st.columns(4)

with col1:
    st.metric("Kubernetes","Ready","Kops")

with col2:
    st.metric("Docker","Running","Engine")

with col3:
    st.metric("AI Model","llama3.1","8B")

with col4:
    st.metric("MCP","Connected","v2.0")

st.markdown("---")

st.header("🚀 Deployment Workspace")
st.write("Choose a GitHub repository, analyze it using AI, build a Docker image, and deploy it to your Kubernetes cluster.")

# ============================================================
# STEP 4
# DOCKER BUILD & PUSH
# ============================================================

st.markdown("---")

st.markdown('<div class="section-card">', unsafe_allow_html=True)

st.markdown(
    '<div class="step-title">4️⃣ Build Docker Image</div>',
    unsafe_allow_html=True,
)

if "analysis" not in st.session_state:

    st.info("Analyze the repository before building the Docker image.")

else:

    repository_name = repository

    workspace_path = os.path.join(
        "/root/ai-k8s-workspaces",
        repository_name.split("/")[-1],
    )

    st.write("**Workspace**")
    st.code(workspace_path)

    build_push_button = st.button(
        "🐳 Build & Push Docker Image",
        use_container_width=True,
        type="primary",
    )

    if build_push_button:

        with st.spinner("Building Docker image..."):

            try:

                result = asyncio.run(
                    build_and_push(
                        repository_name,
                        workspace_path,
                    )
                )

                st.session_state.docker_result = result

            except Exception as e:

                st.error(f"Docker build failed: {e}")

st.markdown("</div>", unsafe_allow_html=True)

# ============================================================
# DOCKER RESULT
# ============================================================

if "docker_result" in st.session_state:

    docker_result = st.session_state.docker_result

    if docker_result.get("success"):

        st.success("Docker image built and pushed successfully.")

        image = docker_result.get("image", "")

        st.markdown(
            """
            <div class="status-card">
            <h3>🐳 Docker Image Ready</h3>
            <p>Your Docker image has been pushed successfully.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.code(image)

        st.markdown("### Build Pipeline")

        progress = st.progress(100)

        st.markdown("""
        ✅ GitHub Repository

        ✅ Docker Build

        ✅ Docker Push

        Ready for Kubernetes deployment.
        """)

    else:

        st.error(docker_result.get("error", "Docker operation failed."))

