# Open questions
Format: id | question | recommendation | status. Owner answers; Claude records the result in RULES/ or ARCH/decisions.md.
Closed questions (answered, removed from here): ARCH/decision_log.md (append-only).
Closed / answered / superseded entries word for word: ARCH/questions_archive.md (search by id).

Confirmed in bulk by the owner 2026-12-06 (package 44, 176 entries): ARCH/questions_archive.md, heading "Confirmed by the owner in bulk 2026-12-06".

## Game rules (owner decides)
- Q333 | Own class professionalism (package 45 P1, Q105): a class with its own professionalism (Колдун, Волшебник) buys it with the same buy_professionalism for the same 300 training (training.professionalism_cost; the owner text of the class gives no price), takes no skills (what the class text gives, e.g. Колдун "2 продвинутых навыка ... 1 ранг ... 1 заклинание", is done by the player with the usual purchases / by hand), at most <character level> times; the count `professionalism` is a formula variable the class numbers read (Колдун spell DC +1 on every odd purchase, Магическая башня +2 base slots per purchase from the second). | say the price if it is not 300 | assumption (package 45)
- Q334 | Race packs with priced traits (package 45 P1, Q309): "the race's priced traits" = every priced race ability of that race that is not a Mordon history (auto: false) and not the buy-out of one (Rahim Flight, Good flight; Skerde Sea dweller, Hold breath); the buy-outs stay single entries (a buy-out without its history makes no sense); the older race tests take the pack without the priced traits (tests/core/race_packs.base_params) and buy the trait after. | as is | assumption (package 45)
