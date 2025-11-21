import click
import csv
import regex as re
import os
from lxml import etree

def souligner(contenu):
	abreviations = re.findall("\([^\)]+\)", contenu)

	for abrev in abreviations:
		abrevSSparentheses = abrev.replace("(", "").replace(")", "")
		abrevModif = ""
		for lettre in abrevSSparentheses:
			lettre = lettre + "_"
			abrevModif += lettre

		contenu = contenu.replace(abrev, abrevModif)
	return contenu


@click.command()
@click.argument("LIVRE")
def autocorrection(livre):
	
	# On récupère le texte du livre
	xml = etree.parse("/home/sbiay/chantiers/code/oc/recuperation-derrer/tei.xml")
	tei = {'tei': "http://www.tei-c.org/ns/1.0"}
	nsalto = {'alto': "http://www.loc.gov/standards/alto/ns-v4#"}

	kabatek = xml.xpath(f"//tei:div[@type='book'][@n='{livre}']//tei:p", namespaces=tei)[0].text
	# On élmite les espaces inutiles en début de chapitre
	kabatek = re.sub("\n +", f"\n", kabatek)
	# On remplace les retours à la ligne par des espaces
	kabatek = kabatek.replace("\n", " ")
	# On élimine les doubles esapces
	kabatek = kabatek.replace("  ", " ")
	kabatek = kabatek.split(" ")
	# On supprime le premier item vide généré par l'indentation du p
	kabatek = kabatek[1:]

	# On ouvre les fichiers alto
	altos = []
	for chemin, dossiers, fichiers in os.walk(f"/home/sbiay/chantiers/code/oc/liv{livre}alto"):
	    for nomFichier in fichiers:
	    	if nomFichier[-3:] == "xml" and nomFichier != "METS.xml":
	        	altos.append(f"/home/sbiay/chantiers/code/oc/liv{livre}alto/" + nomFichier)

	# On crée des compteurs pour parser les textes
	comptOCR = 0

	# Booléen marquant la présence d'un mot tronqué en fin de ligne
	debtroncat = False
	# Fin du mot tronqué en début de ligne suivante
	fintroncat = False
	# On boucle sur chaque fichier alto
	for fichier in sorted(altos):
		xmlalto = etree.parse(fichier)
		lignes = xmlalto.xpath("//alto:String", namespaces=nsalto)

		# Compte des mots contenus dans le fichier alto
		comparaison = []
		# On boucle sur chaque ligne du fichier alto courant
		for ligne in lignes:
			nouvligne = []
			mots = ligne.attrib["CONTENT"]
			# On applique quelques corrections typo pour s'assurer de la conformité à Kabatek
			mots = mots.replace(" ;", ";")
			mots = mots.replace(" :", ";")
			mots = mots.replace(" ,", ",")
			mots = mots.replace("  ", " ")
			# On régularise les âges des espaces avant et après le nombre
			mots = re.sub("([^ ])[\.·]([IXLV]+)[\.·]an", r"\1 .\2. an", mots)
			mots = re.sub("[ ][\.·]([IXLV]+)[\.·]an", r" .\1. an", mots)
			# On ajoute les espaces qui manquent après une virgule
			mots = re.sub("([,;:])(\w)", r"\1 \2", mots)
			# On découpe les mots
			mots = mots.split(" ")
			# On teste si le premier mot de la ligne n'est pas vide (la ligne serait vide)
			if mots[0]:
				# On teste si le dernier mot est tronqué
				if mots[-1][-1] == "-":
					debtroncat = True
				# Boucle sur chaque mot
				for index, mot in enumerate(mots):
					# S'il y a un différentiel de mots, on ajoute des fantômes à Kabatek pour que le code ne plante pas
					if comptOCR == len(kabatek):
						kabatek.append("")

					# Si le dernier mot de la ligne n'est pas tronqué
					if not debtroncat:
						# Si le premier mot de la ligne n'est pas une fin de troncature
						if not fintroncat:
							# On remplit le tableau de comparaison
							comparaison.append([mot, kabatek[comptOCR]])
							# On remplace le contenu
							if not "_" in mot:
								nouvligne.append(kabatek[comptOCR])
							else:
								nouvligne.append(mot)
							comptOCR += 1
						# Si le premier mot de la ligne est une fin de troncature
						else:
							comparaison.append([mot, kabatek[comptOCR]])
							nouvligne.append(mot)
							comptOCR += 1
							fintroncat = False
					# Si le dernier mot de la ligne est tronqué
					else:
						# Si le mot n'est pas le dernier
						if index + 1 < len(mots):
							if not fintroncat:
								# On remplit le tableau de comparaison
								comparaison.append([mot, kabatek[comptOCR]])
								# On remplace le contenu
								if not "_" in mot:
									nouvligne.append(kabatek[comptOCR])
								else:
									nouvligne.append(mot)
								comptOCR += 1
							else:
								comparaison.append([mot, kabatek[comptOCR]])
								nouvligne.append(mot)
								comptOCR += 1
								fintroncat = False
						# Si le mot est le dernier et qu'il est tronqué
						else:
							# On remplit le tableau de comparaison
							comparaison.append([mot, kabatek[comptOCR]])
							# On remplace le contenu
							nouvligne.append(mot)
							# On marque le début de contrature comme traité
							debtroncat = False
							# On marque qu'il y a une fin de troncature à traiter
							fintroncat = True
							
				ligne.attrib["CONTENT"] = " ".join(nouvligne)

		# On exporte le tableau de comparaison
		sortiecsv = "/home/sbiay/chantiers/code/oc/csv/" + fichier.split("/")[-1].replace(".xml", ".csv")
		with open(sortiecsv, mode="w") as csvf:
			ecriveur = csv.writer(csvf, delimiter="\t", quotechar='"')
			for comp in comparaison:
				ecriveur.writerow(comp)
		
		# On affiche la progession
		print("\n")
		print(fichier)
		print("La dernière comparaison est : " + str(comparaison[-1]))

		# On exporte le fichier alto corrigé
		altosortie = fichier.replace(f"liv{livre}alto", "corr-alto")
		xmlalto.write(altosortie, encoding="utf8")


autocorrection()