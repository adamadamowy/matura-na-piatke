# Matura na piątkę

Aplikacja na telefon do ćwiczenia zadań z matury podstawowej z matematyki (maj 2023–2026): powtórki rozłożone w czasie, rozwiązania krok po kroku, ściąga wzorów, poziomy trudności, seria do autobusu, pojedynki ze znajomymi przez link, streak i własna postać. Działa bez internetu.

**Aplikacja:** https://adamadamowy.github.io/matura-na-piatke/

**Instalacja na iPhonie:** otwórz link w Safari → Udostępnij → „Do ekranu początkowego”.

Treść zadań: arkusze CKE, pobrane z [arkusze.pl](https://arkusze.pl). Rozwiązania i podział na poziomy: opracowanie własne z pomocą Claude. To nie jest oficjalna aplikacja CKE.

## Dla rozwijających

Gotowa strona leży w głównym folderze. Źródła są w `zrodla/`: `build_questions.py` tworzy `questions.json`, a `build_iphone.py` składa wersję instalowaną w głównym folderze.
