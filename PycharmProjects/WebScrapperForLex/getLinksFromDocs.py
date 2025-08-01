from docx import Document

def extract_links_with_descriptions(docx_path):
    doc = Document(docx_path)
    result = []

    paras = doc.paragraphs
    i = 0
    while i < len(paras):
        para = paras[i].text.strip()

        if para and 'Hyperlink' in str(paras[i]._element.xml):
            # Found a hyperlink
            link_text = para
            # Check next non-empty paragraph for description
            j = i + 1
            while j < len(paras) and not paras[j].text.strip():
                j += 1
            if j < len(paras):
                description = paras[j].text.strip()
                result.append({"link": link_text, "description": description})
                i = j  # skip the description para
        i += 1

    return result

# Example usage
extracted_data = extract_links_with_descriptions("downloads/Alohida muhofaza qilinadigan tarixiy-madaniy obyektlar.doc")
for item in extracted_data:
    print(item)
