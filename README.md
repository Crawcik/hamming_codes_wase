> Przygotowane na projekt zaliczeniowy WASE

# Kody hamminga - prezentacja funkcjonalności

Wykonane przez: Jan Łopatka, Andrzej Jędrzejczak

Projekt demonstruje zasady i funkcjonalność *kodów hamminga* poprzez prezentację animowaną i przez implementację.
Przykodowane animacje prezentują działanie *kodu hamminga* za pomocą paczki **Manim** połączoną razem z **LaTeX**.
Pozostałe programy służą do implementacji oraz testów *kodów*, które można łączyć z sobą a także mocno konfigurować.
Wszystkie programy zostały przygotowane w języku python.

# Animacje

Do renderowania i budowania animacji wykożystwana jest paczka **manim** do pythona.
Aby renderować sceny trzeba [zainstalować manim](https://docs.manim.community/en/stable/installation/uv.html)

Można za pomocą `pip` lub `uv`. *Jeżeli python nie będzie się budował prawdopodobnie brakuje paczki pango. Ubuntu/Debian: `libpango1.0-dev`*

***Projekt także wymaga dla pythona zasobów i paczek LaTeX!***

Aby renderować scenę należy wykonać komendę:
```sh
# manim <plik> <scena>
manim data_bits_intro_animation.py DataBitsIntro
```
## Lista animacji:

Składają się one na
- **data_bits_intro_animation.py** - przdstawia ułożenie bitów kontrolnych względem danych
- **parity_calculation_animation.py** - przedstawia metodę kalkulacji bitów kontrolnych
- **parity_correction_animation.py** - pokazuje korektę błędów z kodów hamminga
  - ParityCorrectionSetup - budowa bloku danych kodu hamminga
  - ParityCorrectionExample1 - naprawa kodu z błędem w bitach danych
  - ParityCorrectionExample2 - naprawa kodu z błędem w bitach kontrolnych

# Narzędzia i testy

## Generator szumów

Do sprawdzenia poprawności działania programów enkodujących dane z kodami hamminga używanyj jest program `noice_channel.py`.
Generuje on losowe zmiany bitów o określonym natężeniu w argumencie u zapisuje je w danych.

Daje to możliwość testu błędnych danych z zabezpieczeniami w postaci kodów hamminga.

```sh
python noise_channel.py [-h] -n NOISE [-s SKIP] [-o OUTPUT] input
```

> Argument '-s' opuszcza x ilość danych. Domyślnie jest 8 dlatego, że 8 bajtów w enkodowanym pliku przez `hamming_encoder.py`. Są one po to aby uprościć testowanie enkodowanie i dekodowanie


## Enkodowanie/Dekodowanie kodów hamminga

Do tworzenia i odkodowywania plików z kodami hamminga, wykorzystywany jest program `hamming_encoder.py`.
Może on enkodować i dekodować z różnymi  ilościami bitów kontrolnych na dane `-p`.

**Domyślnie** jeśli argument `-p` nie jest ustawiony ilość bitów kontrolnych będzie odpowiadała wielkości danych.
Ustawienie ilości bitów kontrolnych która nie obejmnie wszystkich danych zpowoduje podzielenie ich na *chunki*. Tym samym zwiększając odporność całego bloku danych.

```sh
python hamming_encoder.py [-h] [-o OUTPUT] [-p PARITY] {encode,decode} input
```
## Testy i Analiza różnych konfiguracji

Do analizy i sprawdzania różnych konfiguracji kodów hamminga, można użyć programu `bsc_noise_simulation.py`.
Służy on do symulacji kodów hamminga w różnych warunkach.


Testuje on odporność danych zakodowanych w kodach hamminga. Testowane są konfiguracje danych z wybranego przedziału bitów kontrolnych na wybranym przedziale szumów na kanale przesyłającym dane.

```sh
bsc_noise_simulation.py [-h] [-o OUTPUT] [-p MINPARITY] [-P MAXPARITY] [-n MINNOISE] [-N MAXNOISE] [-s STEPNOISE] [-w DATASIZE] [-i ITERATIONS] [--seed SEED] [-z]

# -p/P - przedział testowanych bitów kontrolnych na chunki danych
# -n/N - przedział testowanych szumów w kanale bitowym (szansa na zmianę bit'a)
# -s   - skok w przedziale testowanych szumów na następny (np. 0.002 -> 0.022, 0.024, 0.026...)
# -w   - rozmiar danych poddawanych w pojedyńczym teście
# -i   - ilość powtórzeń testu. Im większe tym dokładnieszy wynik (nie polecam mniej niż 1000)
# -o   - plik csv z wynikami, domyślnie nieustawione wypisze w terminalu.
# -z   - jeżeli w konfiguracji wystąpi brak powodzenia dla wszystkich iteracji, pominie następne konfiguracje szumów
```

Wynik zapisywany jest w formacie tabeli CSV

# Sprawdzenie kodów hamminga, Przykład

Do testowania można wykonać prostą komendę pokazującą zmiany w natężeniu szumów i częstotliwości pythona.
Poniższa komenda enkoduje ten plik, następnie poddaje go szumom i na końcu uszkodzony plik przez szumy próbóje odtworzyć i wyświetla.

Można przetestować z różnymi szumami i ilościami:
```sh
python3 hamming_encoder.py -p 5 encode README.md | python3 noise_channel.py -n 0.01 - | python hamming_encoder.py decode -
```

**Notatka**

Argument '*p*' odpowiada rozmiarom chunków i bitom kontrolnych na chunk.
- p = 3 -> Hamming(7,3)
- p = 4 -> Hamming(15,4)
- p = 4 -> Hamming(31,5)