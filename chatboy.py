import os
from datetime import datetime
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_MSG = {"role": "system", "content": "Si prijazen asistent, strokovnjak za informatiko."}
messages = [SYSTEM_MSG]

MAX_MESSAGES = 10  # največ sporočil v seznamu messages (vključno s system)


def omeji_zgodovino(msgs, max_len=MAX_MESSAGES):
    """
    Poskrbi, da messages nikoli ne preseže max_len.
    Ohranimo SYSTEM sporočilo in odstranimo najstarejša ostala sporočila.
    """
    if len(msgs) <= max_len:
        return msgs

    # vedno obdrži prvo (system), ostalo reži z leve
    system = msgs[0]
    ostalo = msgs[1:]

    # koliko ostalih smemo imeti
    dovoljeno = max_len - 1
    ostalo = ostalo[-dovoljeno:]  # obdrži zadnjih dovoljeno sporočil

    return [system] + ostalo


def shrani_pogovor_v_datoteko(msgs, ime_datoteke="zgodovina_pogovora.txt"):
    """
    Shrani celoten pogovor v datoteko (append), z datumom/uro na začetek.
    Vsako sporočilo v svoji vrstici.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(ime_datoteke, "a", encoding="utf-8") as f:
        f.write(f"\n=== Pogovor shranjen: {timestamp} ===\n")
        for m in msgs:
            vloga = m.get("role", "unknown")
            vsebina = m.get("content", "")
            # malo “počisti” nove vrstice, da je v eni vrstici (če profesor želi strogo 1 vrstica)
            vsebina_enovrsticno = vsebina.replace("\n", "\\n")
            f.write(f"{vloga}: {vsebina_enovrsticno}\n")


print("--- Klepetalnik je pripravljen! (vpiši 'stop' za izhod) ---")

while True:
    vnos = input("Vi: ")

    if vnos.lower() == "stop":
        # Naloga 3: trajni spomin
        try:
            shrani_pogovor_v_datoteko(messages)
            print("Pogovor shranjen v 'zgodovina_pogovora.txt'.")
        except Exception as e:
            print(f"Napaka pri shranjevanju pogovora: {e}")
        break

    # dodaj user sporočilo
    messages.append({"role": "user", "content": vnos})

    # Naloga 2: omeji zgodovino
    messages = omeji_zgodovino(messages)

    try:
        odgovor = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages
        )

        ai_text = odgovor.choices[0].message.content
        print(f"\nAI: {ai_text}\n")
        messages.append({"role": "assistant", "content": ai_text})

        # Naloga 2: omeji zgodovino tudi po odgovoru
        messages = omeji_zgodovino(messages)

        # Naloga 1: izpis porabe žetonov
        usage = getattr(odgovor, "usage", None)
        if usage:
            # groq SDK običajno ponuja input_tokens/output_tokens/total_tokens
            input_tokens = getattr(usage, "input_tokens", None)
            output_tokens = getattr(usage, "output_tokens", None)
            total_tokens = getattr(usage, "total_tokens", None)

            # fallback za druga imena (če se pojavijo)
            if input_tokens is None:
                input_tokens = getattr(usage, "prompt_tokens", None)
            if output_tokens is None:
                output_tokens = getattr(usage, "completion_tokens", None)

            print("Poraba žetonov:")
            print(f"  - Vprašanje (input): {input_tokens}")
            print(f"  - Odgovor (output): {output_tokens}")
            print(f"  - Skupaj (total): {total_tokens}\n")
        else:
            print("Poraba žetonov: (usage ni na voljo v odgovoru)\n")

    except Exception as e:
        print(f"Prišlo je do napake: {e}")
