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
    background: rgba(255, 255, 255, 0.18);
    border: none;
    border-bottom: 1px solid rgba(255, 255, 255, 0.25);
}

/* Glass buttons (toolbar) */
QPushButton {
    background: rgba(255, 255, 255, 0.25);
    border: 1px solid rgba(255, 255, 255, 0.30);
    border-radius: 8px;
    color: white;
    padding: 6px 12px;
    font-size: 11px;
    font-weight: 500;
}
QPushButton:hover { background: rgba(255, 255, 255, 0.40); }
QPushButton:pressed { background: rgba(255, 255, 255, 0.55); }

/* Primary CTA: "开始播放" */
QPushButton#primaryCta {
    background: rgba(255, 255, 255, 0.95);
    color: #2193b0;
    font-weight: 700;
    padding: 6px 16px;
}

/* List panel container */
#listPanel {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.20);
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
    color: white;
}
QListWidget::item:hover { background: rgba(255, 255, 255, 0.12); }
QListWidget::item:selected { background: rgba(255, 255, 255, 0.18); }

/* SpinBox (interval) */
QSpinBox {
    background: rgba(255, 255, 255, 0.25);
    border: 1px solid rgba(255, 255, 255, 0.30);
    border-radius: 8px;
    color: white;
    padding: 4px 10px;
    font-weight: 600;
}

/* Status bar */
QStatusBar {
    background: transparent;
    color: rgba(255, 255, 255, 0.70);
    border: none;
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
    background: rgba(255, 255, 255, 0.25);
    border: 1px solid rgba(255, 255, 255, 0.40);
    border-radius: 12px;
}
#toolbar QPushButton {
    background: rgba(255, 255, 255, 0.40);
    border: none;
    border-radius: 8px;
    color: white;
    padding: 6px 12px;
    font-size: 11px;
}
#toolbar QPushButton:hover { background: rgba(255, 255, 255, 0.55); }
#toolbar QPushButton#pauseActive {
    background: rgba(255, 255, 255, 0.95);
    color: #2193b0;
    font-weight: 600;
}

/* Status text (bottom) */
#statusText {
    color: rgba(255, 255, 255, 0.70);
    background: transparent;
}

/* Loading card (shown when no image) */
#loadingCard {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.25);
    border-radius: 10px;
    color: rgba(255, 255, 255, 0.90);
}
"""