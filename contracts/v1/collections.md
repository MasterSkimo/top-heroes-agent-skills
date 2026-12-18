# Collections, effets et production : contraintes de saisie

Le schéma décrit le stockage. Les catalogues et contrôles cités ci-dessous décrivent ce que l'éditeur accepte réellement. **Ne pas confondre donnée acceptée par le Worker de synchronisation et valeur validée par l'application** : le Worker valide l'enveloppe, pas les prérequis métier. Un ID est celui du catalogue concerné, pas un nom, une valeur affichée, ou un ID déduit d'un autre système. Un champ inconnu n'est pas un zéro observé. Les valeurs explicites 0 et les listes vides ne sont utilisées que lorsque l'état est connu. Les pourcentages ne sont convertis en points de base que lorsque le champ l'indique, par exemple 1,50 % → 150.

## Décorations et guilde

| Champs | Règles à vérifier |
|---|---|
| `decorationLevels[pieceId]` | Entier de 0 à `game.decorations.pieces[pieceId].levels.length`. 0 = non possédé / aucun niveau enregistré comme acquis. Un ID absent ne justifie pas d'inventer une lecture. |
| `decorationSuitLevels[suitId]` | Entier 0..maximum du set via `decorationMaxRank`. Relever le niveau **actif** du set ; 0 = verrouillé/inactif. Si absent, le moteur estime à partir des pièces ; ne pas enregistrer cette estimation comme relevé. |
| `decorationProgress.{active,complete,season}` | `active[pieceId]` booléen et pièce possédée (niveau > 0) ; `complete` booléen, vrai uniquement si l'ensemble des pièces/sets non listés est confirmé inactif ; `season` entier sûr ≥ 0, ne pas déduire d'un autre écran. |
| `decorationGuildRanks[suitId]` | Seulement sets 23, 37, 51, 56, limites respectives 1, 10, 5, 3 contributeurs. Un niveau par contributeur, entier 1..10 ; `[]` = aucun confirmé, absence = pas vérifié. Ne pas tronquer une liste invalide. |
| `decorationGuildMarchReadings[suitId]` | Valeur plate « All Guild Members March Size » du popup par set, pas celle de la formation. Entier 0..25/100/100/60 pour 23/37/51/56. Prioritaire sur le calcul à partir des contributeurs ; le calcul plafonne chaque niveau à 5. |
| `decorationGuildPieceReadings[pieceId]` | Seulement 137601 / 137602. Soldat ATK/HP du popup de la pièce en **bp**, entier sûr ≥ 0. Respecter l'effet conditionnel de même faction ; ne pas réutiliser le total de la formation. |
| `guildAuraRanks[auraId]`, `guildAuraReadings[auraId]` | Seulement 5004 et 5007. Maximum 10 contributeurs et rangs entiers 1..3 / 1 respectivement ; tableau vide = confirmé aucun. Lecture ATK/HP du popup « Guild-wide Stacked Effect », entier 0..2000 bp, prioritaire sur rangs. Le rang est celui affiché, pas l'identifiant interne. |

Sources : `src/state/normalize.ts`, `src/engine/decorations.ts`, `src/engine/guildAuras.ts`, `src/engine/guildBonusReadings.ts`. Ne pas créer `decorationBonuses` : ancien champ conservé pour compatibilité que le moteur ne lit plus.

## Cosmétiques et skins

| Champs | Règles à vérifier |
|---|---|
| `cosmeticItems[tab][itemId]` | Tabs : `castleSkin`, `castleShield`, `relocation`, `castleWings`, `castleAura`, `castleEffect`, `marchSkin`, `buildingSkin`. ID **de groupe** et niveau exact présents ensemble sous cette tab dans `game.cosmetics` ; retirer l'entrée si non possédé, pas de 0 arbitraire. |
| `activeCastleSkinId`, `activeCastleEffectId`, `activeCastleAuraId` | ID de groupe (chaîne) **déjà possédé** dans la tab respective. `null` = aucun équipé confirmé ; absence = équipement non renseigné. Posséder n'implique pas équiper. |
| `cosmeticSetEligibility[setId]` | Booléen d'éligibilité/visibilité constatée pour un ID de `COSMETIC_SETS`. Ni compteur ni bonus. Absence = non vérifié. |
| `playerDress.levels[groupId]`, `playerDress.complete` | ID de groupe + niveau d'une ligne valide `playerDressRow` (pas l'ID de ligne ni le bonus global). `complete` booléen ; vrai si relevé complet et toutes les entrées sont valides ; faux si partiel, absence si non noté. |
| `heroSkins[]` | IDs numériques entiers distincts de skins possédés. Vérifier `game.heroSkins` : le normaliseur déduplique mais ne valide pas l'appartenance au catalogue. Ce champ ne décrit pas l'équipement d'une formation. |
| `troopSkinCollection[skinId].{owned,troopSkinLevel,troopSkinMedal,troopSkinBreak,troopSkinHonor,levelAtStart,legacyConflicts}` | ID entier positif du catalogue Troop Skin (clé chaîne canonique). `owned` booléen optionnel. Les quatre Field connus sont des entiers sûrs non négatifs ; vérifier les rangs réels des tables niveau, promotion et Honor. `Medal` et `Break` sont deux noms du même rang : pas de valeurs contradictoires. Le niveau affiché peut regrouper plusieurs sous-étapes ; `levelAtStart` uniquement si départ de la barre confirmé et égal au niveau positif enregistré. Honor apparaît en principe à promotion 6, sauf lecture ancienne déjà présente : ne pas inventer un rang ou le déverrouillage d'un effet. `legacyConflicts` contient des observations de migration (`queue`: q1/q2/q3, `source`: active/history, `value`: int sûr ≥ 0 ; deux valeurs distinctes minimum) ; conserver si présent, ne pas en fabriquer. |

Sources : `src/types.ts`, `src/state/normalize.ts`, `src/state/troopSkins.ts`, `src/engine/{cosmeticsInfluence,cosmeticSets,playerDress}.ts`, `src/pages/{CosmeticsPage,HeroSkinsPage,TroopSkinsPage}.tsx`. Les anciens champs `cosmetics` et lectures de progression par queue ne sont pas un nouveau format canonique de collection.

## Traits, équipement et runes

| Champs | Règles à vérifier |
|---|---|
| `lordTraits.active`, `lordTraits.levels[nodeId]` | Activité 10/20 ou `null` (aucun). ID réel de `lordTraitNodes` ; Field entier 0..nombre de niveaux du nœud, 0 si connu non investi. Pour planifier, vérifier prérequis et profession active ; ne pas mettre l'arbre au max sans instruction. |
| `lordGear.pieces[slot].level` | Slot 1..7 ; Field entier 0 = non possédé, sinon `level` interne d'une ligne `lordPiece(game,slot,level)`. Grade/T, étoiles et sous-progression sélectionnent ensemble cette ligne et ne sont pas des champs numériques indépendants. |
| `lordGear.{enchantStage,enchantStep}` | Field entiers non négatifs, paire de `game.lordGear.enchantment`. Le changement de stage remet step à 0, stage 0 = aucun. Ne pas renseigner d'enchantement si les six premiers emplacements n'ont aucun équipement Mythic T2 atteint. L'UI donne ce prérequis mais le normaliseur ne vérifie pas la paire ou le déverrouillage. |
| `runeRefinement[runeType].{level,percent}` | Type et ligne de niveau dans `game.runes`, `level` égal à `runes[runeType].value`. `percent` = Field connu de 0 à 100 % (pas en bp) ; arrondi canonique par troncature à l'entier. Un ancien relevé à un autre niveau est obsolète. |
| `gearRefine[suitGroup][slot][attributeId].{quality,progress}` | Groupe de set et ID exact de ligne dans le slot de la table de raffinage de la version utilisée. Slots 1 arme, 2 armure, 3 bottes, 4 casque. Qualité entière 0..6 (0 non raffiné) et compatible avec la table de la ligne ; progress entier 0..10000 (un palier complet). Ne pas copier un pourcentage ou une stat affichée dans `progress` ; convertir avec `refineProgressFor` seulement si la ligne, sa qualité et sa valeur réelle sont vérifiées. Rareté de ligne ≠ rareté de pièce, bonus de set calculé. Le normaliseur ne contrôle pas l'appartenance groupe/ligne au catalogue. |

Sources : `src/state/normalize.ts`, `src/engine/{lordTraits,lordGear,runeRefinement}.ts`, `src/engine/influence/refine.ts`, `src/pages/{LordGearPage,GearRefinePage}.tsx`.

## Compagnons

- `pets[petId]` est une espèce possédée (clé catalogue). `level` = entier ≥ 1 si connu, sinon `null` ; `breakLv` = rang de promotion existant dans la table de l'espèce (peut commencer à 0 ou 5), sinon `null`. Ne jamais traduire les étoiles en rang brut sans table. Le plafond dépend de l'espèce, de la promotion et du serveur d'origine (`petGrowthLimits` et `petLevelCap`), pas de la saison seule ; ne pas inventer un cap exact si une condition manque. Le normaliseur conserve certains entiers hors catalogue que l'éditeur n'accepte pas.
- `petSpares[petId]` : Field quantité entière sûre non négative sur ID valide ; uniquement les doubles Lv1, à la promotion initiale et non assignés, hors individu gardé. `petIndexLevel` : Field entier 0..maximum de `game.petIndex`, indépendant des niveaux de pets.
- `phantomPals[palId]` : uniquement les Pals débloqués ; nombre d'étoiles entier 0–5 ayant une ligne du catalogue. 0 étoile n'est pas un Pal verrouillé. Absence = aucune possession enregistrée. Ne pas écrire les anciens `phantomPalId/phantomPalStar`. Côté queue, `petId` désigne un pet possédé, `null` = pas de pet, absence = non renseigné.

Sources : `src/engine/influence/pets.ts`, `src/state/normalize.ts`, `src/components/influence/{PetsEditor,PhantomPalsEditor}.tsx`, `src/pages/PetsPage.tsx`.

## Production, villageois et bonus

| Champs | Règles à vérifier |
|---|---|
| `ranchAnimalYield` | Entier sûr ≥ 0 ; viande supplémentaire **par cycle**, pas par heure ; ne rien enregistrer si pas mesuré. |
| `productionContext` | `itemFacilityPrivilege` booléen ; `environmentYieldBps` entier sûr −9900..10000 ; `academyRank` entier 0..6 ; `guildFortLevelInTerritory` entier 0..8 (prend en compte la présence en territoire) ; `guildRuinsYieldBps` entier sûr 0..100000. Champs indépendants ; ne pas doubler une source ni copier un bonus de récolte carte comme bonus bâtiment. |
| `domainEffects[]` | IDs numériques autorisés 2011001 et 100001, uniques ; uniquement effets actifs confirmés. `[]` aucun actif confirmé ; absent non vérifié. Production/ruines est un champ séparé. |
| `villagers.assigned[buildingId][]` | ID d'un bâtiment du catalogue ; ≤ min(4, places du bâtiment à son niveau et sa variante). Chaque entrée : `name` chaîne, `portrait` ID/alias chaîne optionnelle, `payType` optionnel 0..3 (absence inconnue, 0 aucun boost confirmé), 0..3 `skills` de forme `{id,lv}` avec ID de compétence catalogue, `lv` entier 1..rang maximum du skill ou `null`. Vérifier condition saison/bâtiment de la compétence pour sa contribution ; ne pas inventer les compétences d'une copie du même portrait. La normalisation ne suffit pas à valider ces conditions. |
| `villagers.readings[buildingId]` | Comparaison seulement, requiert bâtiment valide et affectation non vide. `signature` doit correspondre au niveau et à la liste ordonnée des entrées/compétences/types de salaire (`villagerSignature`), ne pas réutiliser après changement. `totals` : attribut-id → entier sûr ≥ 0 en unité native (bp pour les attributs pourcentage). `slots` : clés `1:1`…`4:3` (slot:compétence, base 1), mêmes bornes. `active` est legacy et ramené à false, jamais de bonus additionnel par ce champ. |
| `accountBonuses.{blessingAtk,blessingHp,vipLevel,kingdomTitleId,kingdomSeason}` | Les trois premiers sont Field entiers ≥ 0 et plafonds de leurs tables (bénédictions catégories 1/2, VIP). `kingdomTitleId` = ID de la liste de titres ou `null` (aucun). Vérifier que le jeu affiche le titre pour la saison pertinente ; `kingdomSeason` = Field entier connu dans la table, pas la saison générale par supposition. Import hors table ramené à 0 **estimé**, pas à un relevé. |
| `influenceBase[category]` | Clés `BUILDING`, `DECORATION`, `SKIN`, `NEW_TECHNOLOGY`, `PLAYER_RUNE`, `HERO_HONOR`, `LORD_EQUIP`, `PET_CARD`. Field : relevé exact de la **catégorie** du panneau Influence, non négatif, en points, pas un pourcentage ni la somme de formation. Laisser inconnu si non fourni. |

Sources : `src/state/normalize.ts`, `src/engine/{buildingInfluence,production,domainEffects,queueInfluence}.ts`, `src/pages/{BuildingsPage,ProductionPage,AccountBonusesPage}.tsx`.
