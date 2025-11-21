import regex as re

with open("/home/sbiay/chantiers/code/oc/test.txt") as f:
	contenu = f.read()

print(contenu)

abreviations = re.findall("\([^\)]+\)", contenu)

for abrev in abreviations:
	abrevSSparentheses = abrev.replace("(", "").replace(")", "")
	abrevModif = ""
	for lettre in abrevSSparentheses:
		lettre = lettre + "̲"
		abrevModif += lettre
	print(abrevModif)

	contenu = contenu.replace(abrev, abrevModif)

with open("/home/sbiay/chantiers/code/oc/test-modif.txt", mode="w") as f:
	f.write(contenu)