import click
import csv
import regex as re
import os
from lxml import etree

donneesFolio = []

with open("/home/sbiay/chantiers/code/oc/csv/foliotation.csv") as f:
	lecteur = csv.reader(f, delimiter="\t", quotechar='"')
	for l in lecteur:
		donneesFolio.append(l)

def folioSuivant(folio):
	for index, ligne in enumerate(donneesFolio):
		if folio == ligne[1]:
			return donneesFolio[index + 1][1], donneesFolio[index + 1][2]

def colSuivante(colonne):
	for index, lettre in enumerate(["a", "b", "c", "d", "a"]):
		if colonne == lettre:
			return ["a", "b", "c", "d", "a"][index + 1]


@click.command()
@click.argument("LIVRE")
@click.option("-m", "--miseajourtxt", is_flag=True, default=False)
def integration(livre, miseajourtxt):
	bloquerMAJ = ["2", "4", "5"]
	if livre in bloquerMAJ and miseajourtxt:
		return print("Il ne faut pas mettre à jour le texte du livre : des balises ont été ajoutées ici.")


	# TEXTE DU LIVRE EN TEI
	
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

	# On ouvre le fichier global pour  la sortie
	docling = etree.parse("/home/sbiay/chantiers/code/oc/docling/codi.xml")
	eltlivre = docling.xpath(f"//div[@type='book'][@n='{livre}']")[0]
	
	# On nettoie tout le contenu existant du livre
	eltlivre.text = ""
	ancienEnfants = eltlivre.getchildren()
	for index, elt in enumerate(ancienEnfants):
		# On ne supprime pas les deux premiers enfants : pb et cb ; mais tous les autres
		# pb de début de libre
		if index == 0:
			foliotationDebut = elt.attrib["n"]
		# cb de début de livre
		elif index == 1:
			colonneDebut = elt.attrib["n"]
		else:
			# Si l'option de mise à jour est active
			if miseajourtxt:
				eltlivre.remove(elt)

	
	# Si l'option de mise à jour est active
	if miseajourtxt:
	
		# FICHIERS ALTOS DE LA VT

		altos = []
		for chemin, dossiers, fichiers in os.walk(f"/home/sbiay/chantiers/code/oc/vt"):
		    for nomFichier in fichiers:
		    	if nomFichier[5] == livre:
		        	altos.append(f"/home/sbiay/chantiers/code/oc/vt/" + nomFichier)

		
		# COMPARAISON DES TEXTES

		# On crée des compteurs pour parser les textes
		comptOCR = 0
		# Booléen marquant la présence d'un mot tronqué en fin de ligne
		debtroncat = False
		# Fin du mot tronqué en début de ligne suivante
		fintroncat = False

		# On crée une str pour le texte enrichi des abréviations
		txtEnrichi = ""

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
								
				# On reconstitue la ligne complète
				nouvligne = " ".join(nouvligne)
				# On travaille la fin de ligne
				if nouvligne:
					if nouvligne[-1] == "-":
						nouvligne = nouvligne[:-1]
					else:
						nouvligne = nouvligne + " "
					# On l'ajoute au texte du livre
					txtEnrichi += nouvligne

			# On affiche la progession
			print("\n")
			print(fichier)
			print("La dernière comparaison est : " + str(comparaison[-1]))


		# INDENTATION DU TEXTE ENRICHI DES ABRÉVIATIONS

		# Pour les chapitres ou rubriques (indentation à 6 espaces)
		contenu = re.sub("[ ]([IVXL]+\.[ ])", r"\n      \1", txtEnrichi)
		# Pour les paragraphes
		contenu = re.sub("[ ]§(\d+\.[ ])", r"\n      §\1", contenu)

		contenu = contenu.replace("/", "❗")

		# STRUCTURATION PAR ÉLÉMENTS
		
		for ligne in contenu.split("\n"):
			# On supprime les espaces créées par l'indentation
			ligne = re.sub("[ ]{6}", r"", ligne)
			if ligne[0] == "§":
				# La div contenant le paragraphe est un sous élément du chapiteau courant
				par = etree.SubElement(chapCourant, "div")
				par.attrib["type"] = "paragraph"
				# Définition des attributs du paragraphe
				numero = ligne.split(" ")[0]
				# On supprime le numéro initial de la ligne
				ligne = " ".join(ligne.split(" ")[1:])
				par.attrib["n"] = numero.replace("§", "").replace(".", "")
				# On supprime le numéro du contenu
				par.text = ligne
			
			# Si la ligne n'est pas un paragraphe, c'est une rubrique de chapitre
			elif ligne[0] in ["I", "V", "X", "L", "C"]:
				parUnique = None
				chapCourant = etree.Element("div")
				numero = ligne.split(" ")[0]
				chapCourant.attrib["type"] = "chapter"
				chapCourant.attrib["n"] = numero.replace(".", "")
				rubrique = etree.SubElement(chapCourant, "head")
				ligne = " ".join(ligne.split(" ")[1:])
				# Si la ligne comporte un point, il s'agit d'un paragraphe unique
				if ligne.count(".") > 1:
					# On isole le bloc de texte rassemblant rubrique et par
					bloc = ligne
					# On définit la rubrique comme ligne
					ligne = ligne.split(".")[0] + "."
					# On isole le texte du paragraphe
					parUnique = ".".join(bloc.split(".")[1:])[1:]
				rubrique.text = ligne
				rubrique.attrib["type"] = "rubric"
				
				# Si la ligne contenait le texte d'un unique paragraphe
				if parUnique:
					par = etree.SubElement(chapCourant, "div")
					par.attrib["type"] = "paragraph"
					# Définition des attributs du paragraphe
					par.attrib["n"] = "1"
					# Insertion du texte
					par.text = parUnique
				
				eltlivre.append(chapCourant)

		# On exporte le fichier docling enrichi
		docling.write("/home/sbiay/chantiers/code/oc/docling/codi.xml", encoding="UTF-8")

	
	# TRANSFORMATIONS EN MODE TEXTE : indentation, ajout de balises cb et pb ; transformation des abréviations en parenthèses

	with open("/home/sbiay/chantiers/code/oc/docling/codi.xml") as f:
		contenu = f.read()

	contenu = re.sub("([^\n ])(<[/]?div[^>]*>)", r"\1\n\2", contenu)
	contenu = re.sub('''(<div type="paragraph" n="\d+">)([^\n ])''', r"\1\n\2", contenu)
	contenu = re.sub("(<[/]?div[^>]*>)([^\n ])", r"\1\n\2", contenu)
	contenu = contenu.replace(". </div>", ".\n</div>")

	# Création des balises pb et cb (même quand on ne sait pas si on est en début de page)
	contenu = contenu.replace("❗", '''<pb n=""/><cb n=""/>''')

	# On transforme les abréviations en parenthèses
	remplacements = {}
	# Boucle sur chaque mot
	for ligne in contenu.split("\n"):
		mots = ligne.split(" ")
		for mot in mots:

			# On prend tous les mots qui contiennent des _ sauf les facs
			if "_" in mot and not "facs=" in mot:

				if not remplacements.get(mot):
					
					# On élimine les balises
					if "<" in mot:
						mot = mot.split("<")[0]
					elif ">" in mot:
						mot = mot.split(">")[1]
					orig = mot
					
					# Boucle sur chaque lettre
					reg = mot
					abrevEnCours = False
					positions = []

					# On détermine les index des _
					for index, lettre in enumerate(mot):
						if lettre == "_":
							positions.append(index)

					abrevEncours = None
					for index, position in enumerate(positions):

						# Début de la première abréviation
						if index == 0:
							reg = reg[:position-1:] + "(" + reg[position-1]
							abrevEncours = position

						else:
							# Si l'abréviation continue:
							if abrevEncours:
								if position == positions[index -1] + 2:
									reg += orig[position - 1]
									abrevEncours = position
								
								# Si l'abréviation est terminée
								else:
									reg += ")"
									# On ajoute les lettres jusqu'à l'index de la prochaine lettre abrégée
									reg += orig[abrevEncours + 1:position-1]
									reg += "(" + orig[position-1]
									
									abrevEncours = position
					
					# On referme la dernière abréviation
					reg += ")"
					# Si le mot continue après la dernière abréviation
					if len(mot)-1 > positions[-1]:
						reg += orig[positions[-1] + 1:]

					# Inscription du remplacement dans un dict
					remplacements[mot] = reg
					print("\n")
					print(mot)
					print(reg)
					contenu = contenu.replace(mot, reg)



	with open("/home/sbiay/chantiers/code/oc/docling/codi.xml", mode="w") as f:
		f.write(contenu)


	# INFORMATIONS DE CB

	# On ouvre le fichier global
	docling = etree.parse("/home/sbiay/chantiers/code/oc/docling/codi.xml")

	folioCourant = foliotationDebut
	colonCourante = colonneDebut

	# On recherche tous les cb du livre
	cbs = docling.xpath(f"//div[@type='book'][@n='{livre}']//cb")
	for index, cb in enumerate(cbs):
		# On ne change pas le premier cb du livre
		if index != 0:
			cb.attrib["n"] = colSuivante(colonCourante)
			colonCourante = colSuivante(colonCourante)

	# On exporte le fichier docling enrichi
	docling.write("/home/sbiay/chantiers/code/oc/docling/codi.xml", encoding="UTF-8")

	# Suppression des pb inutiles en mode texte
	with open("/home/sbiay/chantiers/code/oc/docling/codi.xml") as f:
		contenu = f.read()
	
	# On supprime les pb placés avant les débuts de colonnes b et c
	contenu = re.sub('''<pb[^>]+><cb n="b"/>''', r'''<cb n="b"/>''', contenu)
	contenu = re.sub('''<pb[^>]+><cb n="d"/>''', r'''<cb n="d"/>''', contenu)
	
	# On ajoute un pb pour les cb a et c qui ne sont pas précédés d'une balise pb
	contenu = re.sub('''([^> \n][ \n]*)<cb n="a"/>''', r'''\1<pb n="" facs=""/><cb n="a"/>''', contenu)
	contenu = re.sub('''([^> \n][ \n]*)<cb n="c"/>''', r'''\1<pb n="" facs=""/><cb n="c"/>''', contenu)
	
	with open("/home/sbiay/chantiers/code/oc/docling/codi.xml", mode="w") as f:
		f.write(contenu)

	
	# INFORMATIONS DE PB

	# On ouvre le fichier global
	docling = etree.parse("/home/sbiay/chantiers/code/oc/docling/codi.xml")
	
	# On recherche tous les pb du livre
	pbs = docling.xpath(f"//div[@type='book'][@n='{livre}']//pb")
	for index, pb in enumerate(pbs):
		# On ne change pas le premier pb du livre
		if index != 0:
			pb.attrib["n"], pb.attrib["facs"] = folioSuivant(folioCourant)
			folioCourant = pb.attrib["n"]

	# On exporte le fichier docling enrichi
	docling.write("/home/sbiay/chantiers/code/oc/docling/codi.xml", encoding="UTF-8")
	


integration()