# -*- coding: utf-8 -*-
with open(r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\build_q1_paper_final_v10.py", "r", encoding="utf-8") as f:
    text = f.read()

# remove whatever trailing part
idx = text.rfind("run_text.font.size = Pt(8.5)")
if idx != -1:
    clean_text = text[:idx + len("run_text.font.size = Pt(8.5)")] + "\n\n"
    tail = '''    output_docx = r"C:\\Users\\Nitya\\.gemini\\antigravity\\scratch\\sentinelnet\\SentinelNet_Research_Paper_Q1_Revised.docx"
    doc.save(output_docx)
    print(f"Word document successfully created and saved to: {os.path.abspath(output_docx)}")

    # Copy to Downloads and Desktop
    downloads_path = r"C:\\Users\\Nitya\\Downloads\\SentinelNet_Research_Paper_Q1_Revised.docx"
    desktop_revised = r"C:\\Users\\Nitya\\OneDrive\\Desktop\\SentinelNet_Research_Paper_Q1_Revised.docx"
    desktop_final_v4 = r"C:\\Users\\Nitya\\OneDrive\\Desktop\\SentinelNet_Research_Paper_Q1_Final_v4.docx"
    desktop_final = r"C:\\Users\\Nitya\\OneDrive\\Desktop\\SentinelNet_Research_Paper_Q1_Final.docx"

    try:
        shutil.copy2(output_docx, downloads_path)
        print(f"Copied to: {downloads_path}")
    except Exception as e:
        print(f"Error copying to Downloads: {e}")

    try:
        shutil.copy2(output_docx, desktop_revised)
        print(f"Copied to: {desktop_revised}")
    except Exception as e:
        print(f"Error copying to Desktop (Revised): {e}")

    try:
        shutil.copy2(output_docx, desktop_final)
        print(f"Copied to: {desktop_final}")
    except Exception as e:
        print(f"Error copying to Desktop (Final): {e}")

    try:
        shutil.copy2(output_docx, desktop_final_v4)
        print(f"Copied to: {desktop_final_v4}")
    except Exception as e:
        print(f"Note on Desktop (v4): {e}")

if __name__ == "__main__":
    build_paper()
'''
    with open(r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\build_q1_paper_final_v10.py", "w", encoding="utf-8") as f:
        f.write(clean_text + tail)
    print("Successfully patched build_q1_paper_final_v10.py")
