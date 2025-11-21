import requests
import json
from bs4 import BeautifulSoup

livres = [1, 2, 3, 4, 5, 6, 7, 8, 9]

codi = {}

for livre in livres:
    url_liv1 = "http://www.romling.uni-tuebingen.de/codi/Codp1.html"
    url_4 = f"http://www.romling.uni-tuebingen.de/codi/codp{livre}.html"
    url_autres = f"http://www.romling.uni-tuebingen.de/codi/codip{livre}.html"
    if livre == 1:
        r = requests.get(url_liv1)
        soup = BeautifulSoup(r.text, 'html.parser')
        codi[1] = soup.body
    elif livre == 4 or livre == 5 or livre == 6 or livre == 7 or livre == 8:
        r = requests.get(url_4)
        soup = BeautifulSoup(r.text, 'html.parser')
        codi[livre] = soup.body
    else:
        r = requests.get(url_autres)
        soup = BeautifulSoup(r.text, 'html.parser')
        codi[livre] = soup.body
        
with open("resultats.xml", mode="w") as f:
    for livre in codi:
        f.write(f'''<div type="book" n="{livre}">\n''')
        f.write(f'''<head>Livre {livre}</head>\n''')
        f.write(f'''<div>Livre {codi[livre]}</div>\n''')
        f.write(f'''</div\n''')
    
    