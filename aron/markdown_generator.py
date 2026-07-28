import os
import re
from urllib.parse import urljoin
from bs4 import BeautifulSoup, NavigableString
from aron import URL # نستخدم محرك الشبكات الخاص بنا لجلب الصفحة!

def download_clean_chapter(url_str, filename, file_directory):
    url = URL(url_str)
    raw_html = url.request()

    # 1. تحليل الـ HTML باستخدام BeautifulSoup
    soup = BeautifulSoup(raw_html, 'html.parser')

    # 2. إزالة الأجزاء غير المخصصة للدراسة (مثل أزرار الشراء وشريط التنقل)
    for element in soup.find_all(['nav', 'header', 'footer', 'script', 'style']):
        element.decompose()

    # استخراج مقال الفصل الأساسي فقط (main article)
    main_content = soup.find('main') or soup.find('body')

    formatted_lines = []
    # 3. المرور على العناصر الأساسية وتنظيمها للدراسة
    
    chapter_name = os.path.splitext(filename)[0]
    chapter_dir = os.path.join(file_directory, chapter_name)
    image_dir = os.path.join(chapter_dir, "images") 
    md_path = os.path.join(chapter_dir, filename)
    
    for elem in main_content.find_all(['h1', 'h2', 'h3', 'p', 'pre', 'li', 'blockquote', "img", "figure", "code"]):
        
        # العناوين الرئيسية والفرعية
        if elem.name in ['h1', 'h2', 'h3']:
            level = "#" * int(elem.name[1])
            formatted_lines.append(f"\n\n{level} {elem.get_text().strip()}\n")

        # بلوكات الكود (مهمة جداً ألا تضيع علامات الأقواس!)
        elif elem.name == 'pre':
            code_text = elem.get_text()
            formatted_lines.append(f"\n```python\n{code_text.strip()}\n```\n")

        # الاقتباسات والملاحظات الهامشية
        elif elem.name == 'blockquote':
            formatted_lines.append(f"\n> 💡 {elem.get_text().strip()}\n")

        # القوائم والخطوات
        elif elem.name == 'li':
            formatted_lines.append(f"* {elem.get_text().strip()}")

        # الفقرات العادية
        elif elem.name == 'p':
            parts = []
            for child in elem.children:
                if isinstance(child, NavigableString):
                    parts.append(str(child))
                elif child.name == "code":
                    parts.append(f'`{child.get_text(strip=True)}`')
                elif child.name in ("b", "strong"):
                    parts.append(f'**{child.get_text(strip=True)}**')
                elif child.name in ("i", "em"):
                    parts.append(f'*{child.get_text(strip=True)}*')
                elif child.name == "a":
                    href = urljoin(url_str, child.get("href", ""))
                    anchor_text = child.get_text(strip=True)
                    parts.append(f'<a href="{href}">{anchor_text}</a>')
            
            text = "".join(parts)
            formatted_lines.append(f"\n{text}")
        
        elif elem.name == "img":
            img_src = elem.get("src")
            if img_src:
                full_url = urljoin(url_str, img_src)
                image_name = download_image(full_url, image_dir)
                formatted_lines.append(
                    f'\n<img src="./images/{image_name}" alt="{elem.get("alt")}" width="100%" height="300px" style="object-fit: contain;">\n'
                )

        elif elem.name == "figure":
            img = elem.find("img")
            caption = elem.find("figcaption")
            if img:
                img_src = img.get("src")
                full_url = urljoin(url_str, img_src)
                image_name = download_image(full_url, image_dir)
                formatted_lines.append("<figure>")
                formatted_lines.append(
                    f'<img src="./images/{image_name}" alt="{elem.get("alt")}" width="100%" height="300px" style="object-fit: contain;">'
                )
                if caption:
                    formatted_lines.append(
                        f'<figcaption style="opacity:0.5;">{caption.get_text(strip=True)}</figcaption>'
                    )
                formatted_lines.append("</figure>")
        # elif elem.name == "code":
        #     if elem.parent.name == "p":
        #         continue
        #     formatted_lines.append(f"`{elem.get_text().strip()}`")
    # تجميع النص وتنسيقه
    final_text = "\n".join(formatted_lines)
    
    # تنظيف المسافات الفارغة المفرطة
    final_text = re.sub(r'\n{3,}', '\n\n', final_text)

    # 4. حفظ الملف بصيغة Markdown / Text مريح جداً للعين
    # print(md_path)
    os.makedirs(os.path.dirname(md_path), exist_ok=True)
    with open(md_path, "w", encoding="utf-8") as file:
        file.write(final_text)

    print(f"✅ تم حفظ الفصل بشكل منظم وصالح للدراسة في: '{filename}'")

def download_image(img_url, output_dir):
    url = URL(img_url)
    image_bytes = url.request(True)
    filename = os.path.basename(img_url.split("?")[0])
    if not filename:
        filename = "image.png"
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, filename)
    with open(path, "wb") as f:
        f.write(image_bytes)
    return filename
chapters = [
    ("https://browser.engineering/onepage.html#preface", "00_1_Preface.md"),
#     ("https://browser.engineering/onepage.html#intro", "01_Browsers_and_the_Web.md"),
#     ("https://browser.engineering/onepage.html#history", "02_History_of_the_Web.md"),
#     ("https://browser.engineering/onepage.html#http", "03_Downloading_Web_Pages.md"),
#     ("https://browser.engineering/onepage.html#graphics", "04_Drawing_to_the_Screen.md"),
#     ("https://browser.engineering/onepage.html#text", "05_Formatting_Text.md"),
#     ("https://browser.engineering/onepage.html#html", "06_Constructing_a_Document_Tree.md"),
#     ("https://browser.engineering/onepage.html#layout", "07_Laying_Out_Pages.md"),
#     ("https://browser.engineering/onepage.html#styles", "08_Applying_User_Styles.md"),
#     ("https://browser.engineering/onepage.html#chrome", "09_Handling_Buttons_and_Links.md"),
#     ("https://browser.engineering/onepage.html#forms", "10_Sending_Information_to_Servers.md"),
#     ("https://browser.engineering/onepage.html#scripts", "11_Running_Interactive_Scripts.md"),
#     ("https://browser.engineering/onepage.html#security", "12_Keeping_Data_Private.md"),
#     ("https://browser.engineering/onepage.html#visual-effects", "13_Adding_Visual_Effects.md"),
#     ("https://browser.engineering/onepage.html#scheduling", "14_Scheduling_Tasks_and_Threads.md"),
#     ("https://browser.engineering/onepage.html#animations", "15_Animating_and_Compositing.md"),
#     ("https://browser.engineering/onepage.html#accessibility", "16_Making_Content_Accessible.md"),
#     ("https://browser.engineering/onepage.html#embeds", "17_Supporting_Embedded_Content.md"),
#     ("https://browser.engineering/onepage.html#invalidation", "18_Reusing_Previous_Computation.md"),
#     ("https://browser.engineering/onepage.html#skipped", "19_What_Wasnt_Covered.md"),
#     ("https://browser.engineering/onepage.html#change", "20_A_Changing_Landscape.md"),
]
# --- التشغيل ---
if __name__ == "__main__":
    download_clean_chapter("https://react.dev/learn/your-first-component", "ReactDev-03-01-Your-First-Component.md")
    # for n in range(1, 5):
    #     download_clean_chapter(
    #         f"https://developer.chrome.com/blog/inside-browser-part{n}/",
    #         f"inside-browser-part{n}.md"
    #     )
    # download_clean_chapter( chapters[0][0],chapters[0][1]) 
     
    # for chapter in chapters:
    #     download_clean_chapter(chapter[0], chapter[1])
