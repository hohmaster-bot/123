# Questions archive (append-only)
Closed, answered or superseded entries of OPEN_QUESTIONS.md, moved here word for word with their ids (package 38 P1).
Where the answer lives: ARCH/decision_log.md. Add new moved entries at the END; never edit old lines.

## Moved in package 38 P1 (closed by the owner decisions of package 38)
- Q280 | Mordon drawbacks: "no wound penalty" = no pain penalty (pain_penalty_per_pain -1); the bleeding loss and the comfort per fight have no rule in RULES, so no number to expose: text until the owner writes them. | write the rules if they should count | proposal (package 37)
- Q283 | Mordon type 5: the history's 5 charges are the -4 counter (spent by hand per attack, spend_charge; the -4 counts in combat while a charge is left: condition charges_left:feat:<id>); the reroll once per long rest and the 10 HP once per short rest stay text (the ability has one charge counter). | say if the reroll needs its own counter | proposal (package 37)
- Q287 | Northerner: Endurance and Toughness are placeholder feats (sample, price 0, no effects) until the owner writes them; the player takes them and links them to the Northerner. | write the two feats | proposal (package 37)

## Moved in package 38 P5
- Q276 | There is no effect editor in the UI yet: the target list is the view effect_targets (for the editor when it comes); a constant gets manual rows in the Sources dialog (editor mode). | as is | assumption (package 37)

## Moved in package 39 P1
- Q289 | Toughness: Hit Dice = the character level (decision 2 assumption); a class or race with extra or fewer hit dice would need its own rule. | as is until classes come | assumption (package 38)
- Q290 | Endurance: Swim = the skill Athletics (skill:athletics); the four Con checks have the new target check:con (the sheet has no Con check number, so they show only on the feat and in the effect list); the two Fort rows show in the Sources of Fort. | as is | assumption (package 38)
- Q294 | Mordon type 3 Banner of Blood says "1 comfort less for fights" too; the owner named only Wall of Bones, so Banner keeps its text (the same two const effects would do it). | add the effects if Banner should count | proposal (package 38)
- Q299 | Effect editor: it is open to the player in play (not only in the editor mode, "everything editable for free"); the race abilities of a race catalog entry keep their effects inside the race and are edited on the character (the taken ability), not in the race catalog; a shipped catalog entry edited gets an override copy in the user file (catalog.md, D21). | as is | assumption (package 38)

## Moved in package 40 (closed by the owner decisions of package 40)
- Q301 | Catalog sources: the user layer is still ONE file per kind (catalogs/<kind>.json, Q152): extra user files <kind>__<name>.json are not loaded, so a shared file of another player has to be imported entry by entry for now; a user file without a label has the label "user" ("Свои"), and the implicit empty user file adds no label to the list; an edited shipped entry keeps the label of its shipped file; a module / label conflict is listed under the catalog window summary. | say if dropped-in files should be loaded as their own source | assumption (package 39)
- Q305 | A race ability taken from the catalog alone brings its granted feats (Wall of Bones -> Toughness) but not the race's statuses / pools / quirks (Dance with blades, static pool ...): those come with the race entry; a taken feat has the source catalog:<id> (add_feat keeps "training"); an ability id shared by two races (vanguard, universality) has the catalog id <id>_<race> for the later races and keeps its id on the character. | as is | assumption (package 39)

## Moved in package 41 (closed by the owner decisions of package 41)
- Q307 | Race base parts (package 40 P2): the parts are stats (every stat:* effect, the Mordon manual +2 choices included), HP (hp_max), other race effects by target (Ragmal mana_max -> "mana"), speed, languages (the race text "choose two languages of the region" goes with it) and type (type tags); ids <race>_<part>, names "<race>: <part>" in Russian (характеристики, хиты, мана, скорость, языки, тип). Azana HP +12 stays the base part "HP" (decision 1) although the owner text names it under Unkillable monster; the static pool goes to Dynamo (its text), so Unkillable monster taken alone has its regeneration status but no pool to pay from. | say if a part should be split / joined differently | assumption (package 40)

## Moved in package 42 (closed by the package 42 text)
- Q320 | Training purchase buttons (package 41 P5): the row has every purchase with a simple choice (stat, skill rank, promote a skill to advanced, HP, base slot, reaction, attention course, weapon grade, combat basics, shield / armor grade, learn a language (1 project, not native), make a language native, new seed, sprout a seed); the purchases with a structured input (professionalism with its skill list, learn a spell with its circle, spell upgrades, buy a maneuver, the comfort exchange, the attention conversions) are not in the row yet. The price shown is the training a dry run of the command spends. | say which of the others are needed | assumption (package 41)

## Moved in package 43 (closed by the owner decisions of package 43)
- Q169 | A hidden item property with tab "base" joins the "not activated" tab; "activated" joins the activated tab (one tab acts, D17). | as is | assumption (package 25)
