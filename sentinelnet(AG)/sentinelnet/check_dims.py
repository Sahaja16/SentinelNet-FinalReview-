import subprocess

for f in ['fig0_architecture.pdf', 'fig1_roc_pr_curves.pdf', 'fig5_confusion_matrix.pdf', 'fig2_adversarial_cloaking.pdf', 'fig4_xai_shap_and_dynamic.pdf', 'fig3_latency_compute_breakdown.pdf']:
    res = subprocess.run(['pdfinfo', f'figures/{f}'], stdout=subprocess.PIPE, text=True)
    for line in res.stdout.splitlines():
        if 'Page size' in line:
            print(f"{f}: {line.strip()}")
