# -*- coding: utf-8 -*-
with open(r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\generate_final_markdown_v10.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.rfind('lines.append("---\\n")')
if idx != -1:
    clean_text = text[:idx + len('lines.append("---\\n")')] + "\n\n"
    tail = '''    full_md = "\\n".join(lines)
    
    # Write to local file
    with open(MD_PATH, "w", encoding="utf-8") as f:
        f.write(full_md)
    print(f"Saved Markdown to: {MD_PATH}")
    
    # Copy to Downloads and Desktop
    shutil.copy2(MD_PATH, DOWNLOADS_PATH)
    print(f"Copied Markdown to: {DOWNLOADS_PATH}")
    shutil.copy2(MD_PATH, DESKTOP_PATH)
    print(f"Copied Markdown to: {DESKTOP_PATH}")

if __name__ == "__main__":
    build_markdown()
'''
    with open(r"C:\Users\Nitya\.gemini\antigravity\scratch\sentinelnet\generate_final_markdown_v10.py", "w", encoding="utf-8") as f:
        f.write(clean_text + tail)
    print("Successfully patched generate_final_markdown_v10.py")
