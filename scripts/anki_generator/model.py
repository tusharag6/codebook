"""
Anki Model and Card Styling definition for Web Technology flashcards.
"""
import genanki

WEB_TECH_MODEL_ID = 1715429182

CSS_STYLING = """
.card {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  font-size: 16px;
  line-height: 1.6;
  text-align: left;
  color: #1e293b;
  background-color: #f8fafc;
  padding: 12px;
  margin: 0;
}

.nightMode .card,
@media (prefers-color-scheme: dark) {
  .card {
    color: #e2e8f0;
    background-color: #0f172a;
  }
}

.card-box {
  max-width: 720px;
  margin: 0 auto;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 24px 28px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -2px rgba(0, 0, 0, 0.05);
}

.nightMode .card-box,
@media (prefers-color-scheme: dark) {
  .card-box {
    background: #1e293b;
    border-color: #334155;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
  }
}

.header-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 16px;
}

.badge {
  display: inline-block;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.5px;
  text-transform: uppercase;
  padding: 3px 10px;
  border-radius: 9999px;
}

.badge-topic {
  background-color: #eff6ff;
  color: #2563eb;
  border: 1px solid #bfdbfe;
}

.nightMode .badge-topic,
@media (prefers-color-scheme: dark) {
  .badge-topic {
    background-color: #1e3a5f;
    color: #60a5fa;
    border-color: #2563eb;
  }
}

.badge-deck {
  background-color: #f1f5f9;
  color: #475569;
  border: 1px solid #e2e8f0;
}

.nightMode .badge-deck,
@media (prefers-color-scheme: dark) {
  .badge-deck {
    background-color: #334155;
    color: #94a3b8;
    border-color: #475569;
  }
}

.question {
  font-size: 19px;
  font-weight: 600;
  line-height: 1.45;
  color: #0f172a;
  margin-bottom: 4px;
}

.nightMode .question,
@media (prefers-color-scheme: dark) {
  .question {
    color: #f8fafc;
  }
}

.divider {
  border: 0;
  height: 1px;
  background: #e2e8f0;
  margin: 20px 0;
}

.nightMode .divider,
@media (prefers-color-scheme: dark) {
  .divider {
    background: #334155;
  }
}

.answer {
  font-size: 15px;
  line-height: 1.65;
  color: #334155;
}

.nightMode .answer,
@media (prefers-color-scheme: dark) {
  .answer {
    color: #cbd5e1;
  }
}

.answer p {
  margin-top: 0;
  margin-bottom: 12px;
}

.answer p:last-child {
  margin-bottom: 0;
}

.answer ul, .answer ol {
  margin-top: 6px;
  margin-bottom: 14px;
  padding-left: 24px;
}

.answer li {
  margin-bottom: 6px;
}

/* Code Formatting */
code {
  font-family: "JetBrains Mono", "Fira Code", Consolas, Monaco, "Courier New", monospace;
  font-size: 13.5px;
  background-color: #f1f5f9;
  color: #e11d48;
  padding: 2px 6px;
  border-radius: 4px;
  border: 1px solid #e2e8f0;
}

.nightMode code,
@media (prefers-color-scheme: dark) {
  code {
    background-color: #0f172a;
    color: #f43f5e;
    border-color: #334155;
  }
}

pre {
  background-color: #0f172a;
  border-radius: 8px;
  padding: 14px 18px;
  margin: 12px 0;
  overflow-x: auto;
  border: 1px solid #334155;
}

pre code {
  font-family: "JetBrains Mono", "Fira Code", Consolas, Monaco, "Courier New", monospace;
  font-size: 13px;
  line-height: 1.5;
  color: #f8fafc;
  background: transparent;
  padding: 0;
  border: none;
  display: block;
}

/* Callout Box */
.callout {
  margin: 14px 0;
  padding: 12px 16px;
  border-left: 4px solid #3b82f6;
  background-color: #eff6ff;
  border-radius: 0 8px 8px 0;
  font-size: 14px;
}

.nightMode .callout,
@media (prefers-color-scheme: dark) {
  .callout {
    background-color: #1e293b;
    border-left-color: #60a5fa;
    color: #e2e8f0;
  }
}

.callout-warning {
  border-left-color: #f59e0b;
  background-color: #fffbeb;
}

.nightMode .callout-warning,
@media (prefers-color-scheme: dark) {
  .callout-warning {
    border-left-color: #fbbf24;
    background-color: #2e2616;
  }
}

/* Tables */
table {
  width: 100%;
  border-collapse: collapse;
  margin: 14px 0;
  font-size: 14px;
}

th, td {
  border: 1px solid #cbd5e1;
  padding: 8px 12px;
  text-align: left;
}

.nightMode th, .nightMode td,
@media (prefers-color-scheme: dark) {
  th, td {
    border-color: #475569;
  }
}

th {
  background-color: #f1f5f9;
  font-weight: 600;
}

.nightMode th,
@media (prefers-color-scheme: dark) {
  th {
    background-color: #334155;
  }
}
"""

def create_web_tech_model():
    return genanki.Model(
        model_id=WEB_TECH_MODEL_ID,
        name="Web Tech In-Depth Card Model",
        fields=[
            {"name": "Question"},
            {"name": "Answer"},
            {"name": "Topic"},
            {"name": "Deck"},
        ],
        templates=[
            {
                "name": "Web Tech Card",
                "qfmt": """
<div class="card-box">
  <div class="header-badges">
    <span class="badge badge-topic">{{Topic}}</span>
    <span class="badge badge-deck">{{Deck}}</span>
  </div>
  <div class="question">{{Question}}</div>
</div>
""",
                "afmt": """
<div class="card-box">
  <div class="header-badges">
    <span class="badge badge-topic">{{Topic}}</span>
    <span class="badge badge-deck">{{Deck}}</span>
  </div>
  <div class="question">{{Question}}</div>
  <hr class="divider">
  <div class="answer">{{Answer}}</div>
</div>
""",
            }
        ],
        css=CSS_STYLING,
    )
