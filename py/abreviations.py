import click


@click.command()
def abreviations():
	with open("/home/sbiay/chantiers/code/oc/docling/codi.xml") as f:
		contenu = f.read()
		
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
	
	# On remplace les mots par longueur dégressives
	compteur = 30
	while compteur > 0:
		for mot in remplacements:
			if len(mot) == compteur:
				contenu = contenu.replace(mot, remplacements[mot])
		compteur -= 1
		
	# DÉTECTER LES MOTS AYANT ENCORE DES _
	for ligne in contenu.split("\n"):
		mots = ligne.split(" ")
		for mot in mots:

			# On prend tous les mots qui contiennent des _ sauf les facs
			if "_" in mot and not "facs=" in mot:
				print(mot)


	with open("/home/sbiay/chantiers/code/oc/docling/codi.xml", mode="w") as f:
		f.write(contenu)


abreviations()