try:
    import pypdf
    reader = pypdf.PdfReader('SentinelNet_6Page.pdf')
    print('Num pages:', len(reader.pages))
    for i, p in enumerate(reader.pages):
        txt = p.extract_text()
        print(f'Page {i+1}: length {len(txt)}')
        first_line = txt.split('\n')[0] if txt else ''
        last_line = txt.split('\n')[-1] if txt else ''
        print(f'   Start: {first_line[:60]}')
        print(f'   End:   {last_line[:60]}')
except Exception as e:
    print('Error:', e)
