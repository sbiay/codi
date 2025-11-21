import regex as re

with open("/home/sbiay/chantiers/code/oc/docling/codi.xml") as f:
	contenu = f.read()

parPrecedent = 1
compteProblemes = 0

for index, l in enumerate(contenu.split('\n')):
	# On teste les numéros de paragraphes
	if '<div type="paragraph"' in l:
		numParagraphe = int(re.findall('<div type="paragraph" n="(\d+)"', l)[0])
		# On compare au numéro de paragraphe précédent
		if numParagraphe == 1 or numParagraphe == parPrecedent +1:
			parPrecedent = numParagraphe
		else:
			compteProblemes +=1
			if compteProblemes < 2:
				print("Ligne : " + str(index + 1))
print("Il reste " + str(compteProblemes) + " problèmes")