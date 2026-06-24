from slideshow import styles


def test_gradient_bg_constant_contains_color_stops():
    """GRADIENT_BG must declare the blue→cyan gradient."""
    assert "#2193b0" in styles.GRADIENT_BG
    assert "#6dd5ed" in styles.GRADIENT_BG
    assert "qlineargradient" in styles.GRADIENT_BG


def test_config_qss_targets_key_widgets():
    """CONFIG_QSS must style toolbar, list panel, primary CTA."""
    qss = styles.CONFIG_QSS
    # objectName selectors used in config_window.py
    assert "#configRoot" in qss
    assert "#toolbarPanel" in qss
    assert "#listPanel" in qss
    assert "#primaryCta" in qss
    # Glassmorphism: rgba + border-radius
    assert "rgba(255, 255, 255" in qss
    assert "border-radius" in qss


def test_slideshow_qss_targets_toolbar_and_loading_card():
    """SLIDESHOW_QSS must style toolbar, status text, loading card."""
    qss = styles.SLIDESHOW_QSS
    assert "#slideshowRoot" in qss
    assert "#toolbar" in qss
    assert "#statusText" in qss
    assert "#loadingCard" in qss
    assert "rgba(255, 255, 255" in qss


def test_styles_module_has_no_side_effects():
    """Importing styles must not require QApplication."""
    # If this test runs, import succeeded — that's the assertion.
    assert styles.CONFIG_QSS != ""
    assert styles.SLIDESHOW_QSS != ""


def test_config_qss_uses_dark_text_for_readability():
    """CONFIG_QSS must use dark text color (#0d3a4a) for contrast on cyan gradient."""
    qss = styles.CONFIG_QSS
    # Buttons must use dark text (not white) for legibility on cyan gradient
    assert "color: #0d3a4a" in qss


def test_slideshow_qss_uses_dark_text_for_readability():
    """SLIDESHOW_QSS must use dark text color (#0d3a4a) for contrast."""
    qss = styles.SLIDESHOW_QSS
    assert "color: #0d3a4a" in qss


def test_config_qss_panel_opacity_increased_for_glass_visibility():
    """Panel backgrounds must be more opaque (>= 0.30) for visible 'frosted glass'."""
    qss = styles.CONFIG_QSS
    # Toolbar panel opacity should be increased from 0.18 to >= 0.30
    assert "rgba(255, 255, 255, 0.30)" in qss or "rgba(255, 255, 255, 0.35)" in qss
    # Button backgrounds more opaque too
    assert "rgba(255, 255, 255, 0.40)" in qss or "rgba(255, 255, 255, 0.45)" in qss