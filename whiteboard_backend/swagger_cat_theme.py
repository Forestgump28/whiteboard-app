# swagger_cat_theme.py
SWAGGER_CAT_CSS = """
<style>
  :root{
    --bg:#f4f1ea;
    --bg-2:#e8e3d8;
    --card:#ffffff;
    --ink:#23252b;
    --muted:#7a7f8a;
    --frame:#3a3f4a;
    --accent:#6366f1;
  }

  body{
    background:
      radial-gradient(1000px 500px at 5% -10%, var(--bg-2), transparent 60%),
      var(--bg) !important;
    color: var(--ink) !important;
    font-family: ui-rounded, "Segoe UI", system-ui, -apple-system, sans-serif !important;
    margin: 0;
  }
  .topbar{
    background: var(--card) !important;
    box-shadow: 0 2px 10px rgba(30,35,50,.08) !important;
  }
  .topbar a, .topbar span, .topbar .link{ color: var(--ink) !important; }
  .swagger-ui{ background: transparent !important; }
  .swagger-ui .info .title{ color: var(--ink) !important; }

  /* endpoint panel: double-line frame */
  .swagger-ui .opblock{
    position: relative;
    border-radius: 16px !important;
    border: 6px solid var(--frame) !important;
    outline: 2px solid var(--frame) !important;
    outline-offset: 4px;
    background: var(--card) !important;
    margin: 46px 0 30px !important;
    box-shadow: 0 6px 20px rgba(30,35,50,.10) !important;
    transition: border-color .15s ease;
  }

  /* ears — bigger */
  .swagger-ui .opblock::before,
  .swagger-ui .opblock::after{
    content: "";
    position: absolute;
    top: -34px;
    width: 80px;
    height: 80px;
    background-size: contain;
    background-repeat: no-repeat;
    background-position: center;
    pointer-events: none;
    transition: top .15s ease, transform .15s ease, background-image .15s ease;
  }
  .swagger-ui .opblock::before{
    left: 14px;
    background-image: url("/assets/cat_ear_left_rest.png");
    transform: rotate(-8deg);
  }
  .swagger-ui .opblock::after{
    right: 14px;
    background-image: url("/assets/cat_ear_right_rest.png");
    transform: rotate(8deg);
  }

  /* paws — bigger, left/right separate */
  .swagger-ui .opblock .opblock-summary{ position: relative; }
  .swagger-ui .opblock .opblock-summary::before,
  .swagger-ui .opblock .opblock-summary::after{
    content: "";
    position: absolute;
    top: 50%;
    width: 40px;
    height: 40px;
    background-size: contain;
    background-repeat: no-repeat;
    background-position: center;
    transform: translateY(-50%);
    transition: height .15s ease, width .15s ease, top .15s ease, background-image .15s ease;
    pointer-events: none;
  }
  .swagger-ui .opblock .opblock-summary::before{
    left: -24px;
    background-image: url("/assets/cat_paw_left_rest.png");
  }
  .swagger-ui .opblock .opblock-summary::after{
    right: -24px;
    background-image: url("/assets/cat_paw_right_rest.png");
  }

  /* expanded state: ears perk, paws tuck */
  .swagger-ui .opblock.is-open{
    border-color: var(--accent) !important;
    outline-color: var(--accent) !important;
  }
  .swagger-ui .opblock.is-open::before{
    top: -44px;
    background-image: url("/assets/cat_ear_left_perk.png");
    transform: rotate(-2deg) scale(1.12);
  }
  .swagger-ui .opblock.is-open::after{
    top: -44px;
    background-image: url("/assets/cat_ear_right_perk.png");
    transform: rotate(2deg) scale(1.12);
  }
  .swagger-ui .opblock.is-open .opblock-summary::before{
    width: 34px;
    height: 34px;
    top: 72%;
    background-image: url("/assets/cat_paw_left_tuck.png");
  }
  .swagger-ui .opblock.is-open .opblock-summary::after{
    width: 34px;
    height: 34px;
    top: 72%;
    background-image: url("/assets/cat_paw_right_tuck.png");
  }

  /* centered title */
  .swagger-ui .opblock .opblock-summary{
    justify-content: center !important;
    text-align: center !important;
    padding-left: 16px !important;
    padding-right: 16px !important;
    gap: 10px;
  }
  .swagger-ui .opblock .opblock-summary-path,
  .swagger-ui .opblock .opblock-summary-description{
    text-align: center !important;
  }

  /* method colors */
  .swagger-ui .opblock .opblock-summary-method{ border-radius: 10px !important; }
  .swagger-ui .opblock.opblock-get  .opblock-summary-method{ background: #3b82f6 !important; }
  .swagger-ui .opblock.opblock-post .opblock-summary-method{ background: #22c55e !important; }
  .swagger-ui .opblock.opblock-put  .opblock-summary-method{ background: #f59e0b !important; }
  .swagger-ui .opblock.opblock-delete .opblock-summary-method{ background: #ef4444 !important; }

  .swagger-ui .highlight-code,
  .swagger-ui .microlight{ border-radius: 12px !important; }

  .swagger-ui section.models{
    border-radius: 16px !important;
    border: 6px solid var(--frame) !important;
    outline: 2px solid var(--frame) !important;
    outline-offset: 4px;
    background: var(--card) !important;
  }

  .swagger-ui .btn.try-out__btn{ border-radius: 10px !important; }
</style>
"""

SWAGGER_CAT_JS = """
<script>
(function () {
  document.addEventListener('click', function (e) {
    var summary = e.target.closest('.opblock-summary');
    if (!summary) return;
    var block = summary.closest('.opblock');
    if (!block) return;
    requestAnimationFrame(function () { void block.offsetHeight; });
  });
})();
</script>
"""