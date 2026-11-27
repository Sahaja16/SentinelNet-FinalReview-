import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os

def create_clean_architecture():
    # Standard IEEE width and proportion: 7.2 inches wide by 4.4 inches high
    fig, ax = plt.subplots(figsize=(7.4, 4.5), dpi=300)
    ax.set_xlim(0, 102)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Color Palette - Professional IEEE Journal Style
    c_blue = '#1E3A8A'      # Deep Navy
    c_cyan = '#0284C7'      # Blue / Sky
    c_green = '#15803D'     # Forest Green (Fast Path)
    c_red = '#B91C1C'       # Burgundy / Red (Escalated)
    c_slate = '#475569'     # Slate Gray
    c_border = '#0F172A'    # Border
    c_amber = '#D97706'     # Amber / Triage

    # 1. Input Box (Left)
    ax.add_patch(patches.FancyBboxPatch((2, 60), 16, 26, boxstyle="round,pad=1.0", fc='#E0E7FF', ec=c_blue, lw=1.5))
    ax.text(10, 78, "Candidate URL", fontsize=8.5, fontweight='bold', ha='center', va='center', color=c_blue)
    ax.text(10, 70, "u in U\n(RFC 3986)", fontsize=7.5, ha='center', va='center', color='#334155')
    ax.text(10, 64, "Pre-flight DNS\n& SSRF Guard", fontsize=7, ha='center', va='center', color='#475569', style='italic')

    # Arrow 1: Input to Dual Channels
    ax.annotate('', xy=(24, 82), xytext=(19, 74), arrowprops=dict(arrowstyle="->", color=c_border, lw=1.2))
    ax.annotate('', xy=(24, 60), xytext=(19, 72), arrowprops=dict(arrowstyle="->", color=c_border, lw=1.2))

    # 2. Channel 1: Static Machine Learning Triage (Top)
    ax.add_patch(patches.FancyBboxPatch((24, 72), 22, 22, boxstyle="round,pad=1.0", fc='#EFF6FF', ec=c_cyan, lw=1.5))
    ax.text(35, 89, "Static ML Channel", fontsize=8.5, fontweight='bold', ha='center', va='center', color=c_cyan)
    ax.text(35, 82, "33-D Lexical Extraction\nRandom Forest Ensemble\n(5-Fold CV, n=150, d=16)", fontsize=7, ha='center', va='center', color='#334155')
    ax.text(35, 75, "R_static in [0, 1]", fontsize=7.5, fontweight='bold', ha='center', va='center', color='#0369A1')

    # 3. Channel 2: Hardened Docker Dynamic Sandbox (Bottom)
    ax.add_patch(patches.FancyBboxPatch((24, 45), 22, 24, boxstyle="round,pad=1.0", fc='#F0FDF4', ec=c_green, lw=1.5))
    ax.text(35, 64, "Docker Sandbox", fontsize=8.5, fontweight='bold', ha='center', va='center', color=c_green)
    ax.text(35, 56, "Headless Chromium 120\n(Playwright, rootless)\nEgress: 80/443/53 only", fontsize=7, ha='center', va='center', color='#334155')
    ax.text(35, 48, "R_dynamic in [0, 1]", fontsize=7.5, fontweight='bold', ha='center', va='center', color='#166534')

    # Sandbox Failure / Fallback Arrow
    ax.annotate('', xy=(10, 22), xytext=(35, 44), arrowprops=dict(arrowstyle="->", color='#DC2626', lw=1.2, ls='--'))
    ax.text(20, 31, "Timeout / Error\n(Quarantine Queue)", fontsize=6.5, ha='center', va='center', color='#DC2626', style='italic')

    # Status Box (Bottom Left)
    ax.add_patch(patches.FancyBboxPatch((2, 10), 16, 18, boxstyle="round,pad=0.8", fc='#FEF2F2', ec='#DC2626', lw=1.2))
    ax.text(10, 22, "Operational Status", fontsize=7.5, fontweight='bold', ha='center', va='center', color='#B91C1C')
    ax.text(10, 15, "INSUFFICIENT_EVID.\n(24 URLs in Holdout)", fontsize=6.5, ha='center', va='center', color='#7F1D1D')

    # Arrows to Decision Triage Module
    ax.annotate('', xy=(49, 77), xytext=(47, 82), arrowprops=dict(arrowstyle="->", color=c_border, lw=1.2))
    ax.annotate('', xy=(49, 67), xytext=(47, 58), arrowprops=dict(arrowstyle="->", color=c_border, lw=1.2))

    # 4. Decision Triage Module (Center FSM)
    ax.add_patch(patches.FancyBboxPatch((49, 56), 22, 34, boxstyle="round,pad=1.0", fc='#FFFBEB', ec=c_amber, lw=1.5))
    ax.text(60, 85, "Decision Triage", fontsize=8.5, fontweight='bold', ha='center', va='center', color='#B45309')
    ax.text(60, 79, "Deterministic FSM\n(K_max = 3 iterations)", fontsize=7, ha='center', va='center', color='#78350F')
    ax.text(60, 72, "Concordance Check\n|R_static - R_dynamic| <= 0.35", fontsize=6.5, ha='center', va='center', color='#92400E')
    ax.text(60, 65, "Bounded Tool Probes:\nFETCH_NETWORK_LOG\nFETCH_TIMELINE", fontsize=6.5, ha='center', va='center', color='#451A03', style='italic')
    ax.text(60, 58, "C_da in [0.50, 1.00]", fontsize=7, fontweight='bold', ha='center', va='center', color='#B45309')

    # Routing Paths Out of Triage
    # Path A: Benign Fast Path (Green arrow up/right)
    ax.annotate('', xy=(75, 84), xytext=(72, 79), arrowprops=dict(arrowstyle="->", color=c_green, lw=1.5))
    ax.text(71.5, 86, "Fast Path\n(49.3%)", fontsize=6.5, fontweight='bold', ha='right', va='bottom', color=c_green)

    # Path B: Forensic Escalated Path (Red arrow down/right)
    ax.annotate('', xy=(75, 54), xytext=(72, 60), arrowprops=dict(arrowstyle="->", color=c_red, lw=1.5))
    ax.text(71.5, 52, "Escalated\n(50.1%)", fontsize=6.5, fontweight='bold', ha='right', va='top', color=c_red)

    # 5. Layer 4A: Fast Path Box (Top Right)
    ax.add_patch(patches.FancyBboxPatch((75, 75), 21, 18, boxstyle="round,pad=0.8", fc='#F0FDF4', ec=c_green, lw=1.4))
    ax.text(85.5, 88, "Benign Fast Path", fontsize=8, fontweight='bold', ha='center', va='center', color=c_green)
    ax.text(85.5, 82, "Skip Forensic Engine\nw_s=0.375, w_d=0.625\n(-78.4% CPU Savings)", fontsize=6.5, ha='center', va='center', color='#166534')
    ax.text(85.5, 76, "Seal SHA-256 Manifest", fontsize=6.5, ha='center', va='center', color='#15803D', style='italic')

    # 6. Layer 4B: Evidence Forensic Engine (Middle Right)
    ax.add_patch(patches.FancyBboxPatch((75, 40), 21, 25, boxstyle="round,pad=0.8", fc='#FEF2F2', ec=c_red, lw=1.4))
    ax.text(85.5, 60, "Evidence Forensic Engine", fontsize=8, fontweight='bold', ha='center', va='center', color=c_red)
    ax.text(85.5, 52, "Observed Activity Timeline\nDropzone & IOC Graph\nMITRE ATT&CK Mapping\n(T1598.003, T1056.002, T1566.002)", fontsize=6.5, ha='center', va='center', color='#7F1D1D')
    ax.text(85.5, 43, "R_forensic in [0, 1]", fontsize=7, fontweight='bold', ha='center', va='center', color='#991B1B')

    # Clean Non-Overlapping Routing to Final Fusion:
    # 1. Escalated path goes directly down from Forensic Engine (x=85.5, y=39.5) to Fusion (x=85.5, y=33)
    ax.annotate('', xy=(85.5, 33), xytext=(85.5, 39.5), arrowprops=dict(arrowstyle="->", color=c_red, lw=1.4))
    ax.text(85.5, 36.5, "Forensic Signals", fontsize=6, color=c_red, ha='center', va='center', style='italic')

    # 2. Fast Path bypass routes cleanly around the outside right border (x=96 -> 99 -> 99 -> 96)
    # Fast path right edge is at 96, y=84
    ax.plot([96, 99.5, 99.5, 96], [84, 84, 21, 21], color=c_green, lw=1.4, ls='--')
    ax.annotate('', xy=(95.5, 21), xytext=(99.5, 21), arrowprops=dict(arrowstyle="->", color=c_green, lw=1.4))
    ax.text(100.2, 53, "Fast Path Bypass (Telemetry & Hashes)", fontsize=6, color=c_green, rotation=-90, va='center', ha='left', fontweight='bold')

    # 7. Linear Evidence Fusion & Explainability (Bottom Right)
    ax.add_patch(patches.FancyBboxPatch((46, 8), 50, 24, boxstyle="round,pad=1.0", fc='#F8FAFC', ec=c_blue, lw=1.5))
    ax.text(71, 28, "Canonical Linear Evidence Fusion & Tripartite XAI", fontsize=8, fontweight='bold', ha='center', va='center', color=c_blue)
    ax.text(71, 21, "R_fused = w_s*R_static + w_d*R_dynamic + w_f*R_forensic\nCanonical Threat Verdict: { BENIGN, SUSPICIOUS, MALICIOUS }", fontsize=7, ha='center', va='center', color='#1E293B')
    ax.text(71, 13, "Tripartite XAI: Tree-SHAP Lexical + Dynamic Rule Weights + Cross-Check Matrix\nMongoDB Persistent Record Sealed with SHA-256 Digest", fontsize=6.5, ha='center', va='center', color='#475569', style='italic')

    plt.tight_layout()
    output_png = os.path.join("figures", "fig0_architecture.png")
    output_pdf = os.path.join("figures", "fig0_architecture.pdf")
    plt.savefig(output_png, dpi=300, bbox_inches='tight')
    plt.savefig(output_pdf, bbox_inches='tight')
    plt.close()
    print(f"Clean architecture figure generated at: {output_png} and {output_pdf}")

if __name__ == "__main__":
    create_clean_architecture()
