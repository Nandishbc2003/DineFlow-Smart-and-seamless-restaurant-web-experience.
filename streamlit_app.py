"""Cluck & Crust AI Startup Ready: normal web app rendered inside Streamlit Python.

How it works
------------
1. Python reads the real web app from frontend/ (index.html + styles.css + app.js).
2. Python inlines CSS and JavaScript into one HTML bundle.
3. Python embeds optimized food photos as data URIs, so images work inside
   the Streamlit component iframe without any static-file server.
4. streamlit_web/local_api.js replaces frontend/js/api.js inside Streamlit.
   It answers the same /api/... calls in the browser (localStorage demo DB),
   so menu, cart, checkout, tracking, reservations, admin and kitchen all work.
5. Optional production mode: set API_BASE_URL in Streamlit secrets to your
   deployed backend (Render/Railway). The same web app then talks to real APIs.

Normal web app mode is unchanged: python backend/run.py
Streamlit mode: streamlit run streamlit_app.py
"""

import base64
import importlib.util
import io
import json
import sys
import types
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parent
FRONTEND = ROOT / "frontend"
IMG_DIR = FRONTEND / "assets" / "img"


def secret(name, default=""):
    try:
        return str(st.secrets.get(name, default) or default)
    except Exception:
        return default


def _load_module(name, relative_path):
    path = ROOT / relative_path
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_seed():
    """Read menu and AI seed from backend so Streamlit and backend stay in sync.

    seed_data.py uses relative imports (.locations, .menu_expansion), so load
    it inside a tiny package shim instead of as a bare file module.
    """
    locations = _load_module("cc_locations", "backend/app/locations.py")
    expansion = _load_module("cc_menu_expansion", "backend/app/menu_expansion.py")
    pkg = types.ModuleType("cc_backend_pkg")
    pkg.__path__ = []
    sys.modules["cc_backend_pkg"] = pkg
    sys.modules["cc_backend_pkg.locations"] = locations
    sys.modules["cc_backend_pkg.menu_expansion"] = expansion
    spec = importlib.util.spec_from_file_location(
        "cc_backend_pkg.seed_data", ROOT / "backend/app/seed_data.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    ai_module = _load_module("cc_ai_engine", "backend/app/ai_engine.py")
    return {
        "categories": [list(x) for x in module.CATEGORIES],
        "products": [list(x) for x in module.PRODUCTS],
        "coupons": [list(x) for x in module.COUPONS],
        "outlets": [list(x) for x in module.OUTLETS],
        "blog": [list(x) for x in module.BLOG],
        "ai_features": ai_module.FEATURES,
    }


@st.cache_data(show_spinner=False)
def image_data_uris(max_px=900, quality=72):
    """Optimized base64 images for the Streamlit iframe."""
    images = {}
    try:
        from PIL import Image
    except Exception:
        Image = None

    for path in sorted(IMG_DIR.glob("*.jpg")):
        try:
            if Image is not None:
                with Image.open(path) as img:
                    img = img.convert("RGB")
                    img.thumbnail((max_px, max_px))
                    buffer = io.BytesIO()
                    img.save(buffer, format="JPEG", quality=quality, optimize=True)
                    raw = buffer.getvalue()
            else:
                raw = path.read_bytes()
            images[path.name] = "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii")
        except Exception:
            continue
    return images


def safe_json(value):
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")


def safe_script(js):
    """Inline JS must never close its own script tag inside the iframe."""
    return js.replace("</script", "<\\/script")


@st.cache_data(show_spinner=False)
def build_bundle(api_base, image_base, db_version, max_px, quality):
    index_html = (FRONTEND / "index.html").read_text(encoding="utf-8")
    css = (FRONTEND / "css" / "styles.css").read_text(encoding="utf-8")
    app_js = (FRONTEND / "js" / "app.js").read_text(encoding="utf-8")
    local_api_js = (ROOT / "streamlit_web" / "local_api.js").read_text(encoding="utf-8")

    # Images inside Streamlit iframe: embedded data URI first, optional CDN/base second.
    app_js = app_js.replace(
        'const img = name => "/assets/img/" + name;',
        'const img = name => (window.CC_IMAGES && window.CC_IMAGES[name]) || '
        '((window.CC_IMAGE_BASE || "/assets/img/") + name);',
    )

    images = {} if image_base else image_data_uris(max_px=max_px, quality=quality)
    config_js = (
        "window.CC_SEED = " + safe_json(load_seed()) + ";\n"
        "window.CC_IMAGES = " + safe_json(images) + ";\n"
        "window.CC_IMAGE_BASE = " + safe_json(image_base) + ";\n"
        "window.CC_API_BASE = " + safe_json(api_base) + ";\n"
        "window.CC_DB_VERSION = " + safe_json(str(db_version)) + ";\n"
    )

    style_tag = "<style>\n" + css.replace("</style", "<\\/style") + "\n</style>"
    api_tag = "<script>\n" + safe_script(config_js + "\n" + local_api_js) + "\n</script>"
    app_tag = "<script>\n" + safe_script(app_js) + "\n</script>"

    bundle = index_html
    if '<link rel="stylesheet" href="/css/styles.css">' in bundle:
        bundle = bundle.replace(
            '<link rel="stylesheet" href="/css/styles.css">', style_tag)
    else:
        bundle = bundle.replace("</head>", style_tag + "\n</head>", 1)

    if '<script src="/js/api.js"></script>' in bundle:
        bundle = bundle.replace('<script src="/js/api.js"></script>', api_tag)
    else:
        bundle = bundle.replace("</body>", api_tag + "\n</body>", 1)

    if '<script src="/js/app.js"></script>' in bundle:
        bundle = bundle.replace('<script src="/js/app.js"></script>', app_tag)
    else:
        bundle = bundle.replace("</body>", app_tag + "\n</body>", 1)
    return bundle


def main():
    st.set_page_config(
        page_title="Cluck & Crust",
        page_icon="🍗",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    # Make Streamlit chrome disappear so it feels like a normal web app.
    st.markdown(
        """
        <style>
          header[data-testid="stHeader"] { display: none !important; }
          footer { display: none !important; }
          [data-testid="stToolbar"] { display: none !important; }
          [data-testid="stDecoration"] { display: none !important; }
          .block-container {
            max-width: 100% !important;
            padding: 0 !important;
            margin: 0 !important;
          }
          iframe { width: 100% !important; border: 0 !important; display: block; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if "db_version" not in st.session_state:
        st.session_state.db_version = 3  # 448 dishes + 40 outlets + credit memos

    api_base = secret("API_BASE_URL", "").rstrip("/")
    image_base = secret("IMAGE_BASE_URL", "")
    if image_base and not image_base.endswith("/"):
        image_base += "/"

    with st.sidebar:
        st.title("🍗 Cluck & Crust")
        if api_base:
            st.success("Mode: Streamlit + real backend API")
            st.caption(api_base)
        else:
            st.info("Mode: Streamlit local web app demo")
            st.caption("Orders, users and reservations save in this browser.")
        st.markdown(
            "**Demo logins**\n\n"
            "- Customer: `demo@cluckandcrust.in / demo123`\n"
            "- Admin: `admin@cluckandcrust.in / admin123`\n"
            "- Kitchen: `kitchen@cluckandcrust.in / kitchen123`"
        )
        height = st.slider("Web app height", 700, 1700, 1050, step=50, key="web_height")
        image_mode = st.selectbox(
            "Image quality",
            ["Fast (640px)", "Balanced (900px)", "Sharp (1200px)"],
            index=0,
            key="image_mode",
        )
        if st.button("Reset demo data", key="reset_demo_data"):
            st.session_state.db_version += 1
            st.rerun()
        if st.button("Clear bundle cache", key="clear_bundle_cache"):
            st.cache_data.clear()
            st.rerun()
        st.caption("Deploy file: streamlit_app.py")

    max_px, quality = {
        "Fast (640px)": (640, 66),
        "Balanced (900px)": (900, 72),
        "Sharp (1200px)": (1200, 78),
    }[image_mode]

    if api_base:
        st.caption("Backend mode: real API connected from Streamlit secrets.")
    else:
        st.caption(
            "Local backend ON inside Streamlit. No secret keys needed for "
            "menu, cart, checkout sandbox, tracking, reservations, admin, "
            "kitchen and AI Lab. Live Razorpay only needs keys later."
        )
    bundle = build_bundle(
        api_base=api_base,
        image_base=image_base,
        db_version=st.session_state.db_version,
        max_px=max_px,
        quality=quality,
    )
    components.html(bundle, height=height, scrolling=True)


if __name__ == "__main__":
    main()
