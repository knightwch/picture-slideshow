"""QSS stylesheets for the glassmorphism UI.

Constants are plain strings (no QApplication needed to import).
"""

GRADIENT_BG = """
QMainWindow, QWidget#configRoot, QWidget#slideshowRoot {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:1,
        stop:0 #2193b0, stop:1 #6dd5ed
    );
}
"""


CONFIG_QSS = GRADIENT_BG + """
/* Toolbar glass panel */
#toolbarPanel {
    background: rgba(255, 255, 255, 0.35);
    border: none;
    border-bottom: 1px solid rgba(255, 255, 255, 0.45);
}

/* Glass buttons (toolbar) */
QPushButton {
    background: rgba(255, 255, 255, 0.45);
    border: 1px solid rgba(255, 255, 255, 0.50);
    border-radius: 8px;
    color: #0d3a4a;
    padding: 6px 12px;
    font-size: 11px;
    font-weight: 600;
}
QPushButton:hover { background: rgba(255, 255, 255, 0.60); }
QPushButton:pressed { background: rgba(255, 255, 255, 0.75); }

/* Primary CTA: "开始播放" */
QPushButton#primaryCta {
    background: #0d3a4a;
    color: white;
    font-weight: 700;
    padding: 6px 16px;
    border: 1px solid rgba(255, 255, 255, 0.40);
}
QPushButton#primaryCta:hover { background: #1a4d5c; }

/* List panel container */
#listPanel {
    background: rgba(255, 255, 255, 0.30);
    border: 1px solid rgba(255, 255, 255, 0.40);
    border-radius: 12px;
}

/* List widget + items */
QListWidget {
    background: transparent;
    border: none;
    outline: none;
}
QListWidget::item {
    background: transparent;
    border-radius: 8px;
    padding: 10px;
    margin-bottom: 4px;
    color: #0d3a4a;
}
QListWidget::item:hover { background: rgba(255, 255, 255, 0.40); }
QListWidget::item:selected {
    background: rgba(255, 255, 255, 0.65);
    color: #0a2a38;
    font-weight: 600;
}

/* SpinBox (interval) */
QSpinBox {
    background: rgba(255, 255, 255, 0.45);
    border: 1px solid rgba(255, 255, 255, 0.50);
    border-radius: 8px;
    color: #0d3a4a;
    padding: 4px 10px;
    font-weight: 700;
}

/* Status bar */
QStatusBar {
    background: transparent;
    color: #0d3a4a;
    border: none;
    font-weight: 500;
}
"""


SLIDESHOW_QSS = """
#slideshowRoot {
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:1,
        stop:0 #2193b0, stop:1 #6dd5ed
    );
}

/* Top glass toolbar */
#toolbar {
    background: rgba(255, 255, 255, 0.40);
    border: 1px solid rgba(255, 255, 255, 0.55);
    border-radius: 12px;
}
#toolbar QPushButton {
    background: rgba(255, 255, 255, 0.50);
    border: 1px solid rgba(255, 255, 255, 0.40);
    border-radius: 8px;
    color: #0d3a4a;
    padding: 6px 12px;
    font-size: 11px;
    font-weight: 600;
}
#toolbar QPushButton:hover { background: rgba(255, 255, 255, 0.70); }
#toolbar QPushButton#pauseActive {
    background: #0d3a4a;
    color: white;
    font-weight: 700;
    border: 1px solid rgba(255, 255, 255, 0.50);
}

/* Status text (bottom) */
#statusText {
    color: #0d3a4a;
    background: rgba(255, 255, 255, 0.55);
    border-radius: 10px;
    padding: 4px 12px;
    font-weight: 500;
}

/* Loading card (shown when no image) */
#loadingCard {
    background: rgba(255, 255, 255, 0.40);
    border: 1px solid rgba(255, 255, 255, 0.55);
    border-radius: 12px;
    color: #0d3a4a;
    font-size: 14px;
    font-weight: 600;
    padding: 20px;
}
"""