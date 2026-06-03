/**
 * WordUp - Lógica del quiz
 * Fase 7: navegación por teclado, animaciones de respuesta,
 *         transición entre tarjetas.
 *
 * Se separó de quiz.html a un archivo JS independiente
 * para mantener la capa de interfaz organizada.
 * El HTML solo define la estructura; este archivo define el comportamiento.
 */

document.addEventListener("DOMContentLoaded", () => {

    const card        = document.getElementById("flashcard");
    const buttons     = document.getElementById("answerButtons");
    const hint        = document.getElementById("flipHint");
    const kbdHint     = document.getElementById("kbdHint");
    const formWrong   = document.getElementById("formWrong");
    const formCorrect = document.getElementById("formCorrect");

    let flipped = false;

    // ----------------------------------------------------------
    // Voltear la tarjeta
    // ----------------------------------------------------------

    function flipCard() {
        if (flipped) return;
        card.classList.add("flipped");
        buttons.style.display = "flex";
        hint.style.display    = "none";
        if (kbdHint) kbdHint.textContent = "← No la sabía  |  → La sabía";
        flipped = true;
    }

    // Clic en la tarjeta
    card.addEventListener("click", flipCard);

    // ----------------------------------------------------------
    // Animación de respuesta y envío del formulario
    // ----------------------------------------------------------

    function answerWith(correct) {
        if (!flipped) return;

        const animClass = correct ? "bounce-out" : "shake-out";
        card.classList.add(animClass);

        // Esperar a que termine la animación antes de enviar
        card.addEventListener("animationend", () => {
            if (correct) {
                formCorrect.submit();
            } else {
                formWrong.submit();
            }
        }, { once: true });
    }

    // Clic en botones visuales (los formularios reales están ocultos)
    document.getElementById("btnWrong")?.addEventListener("click", () => answerWith(false));
    document.getElementById("btnCorrect")?.addEventListener("click", () => answerWith(true));

    // ----------------------------------------------------------
    // Navegación por teclado
    // ----------------------------------------------------------
    // Espacio → voltear tarjeta
    // ← (ArrowLeft)  → no la sabía
    // → (ArrowRight) → la sabía
    // ----------------------------------------------------------

    document.addEventListener("keydown", (e) => {
        // Ignorar si el foco está en un input o botón
        if (["INPUT", "BUTTON", "TEXTAREA"].includes(document.activeElement.tagName)) return;

        switch (e.key) {
            case " ":
            case "Space":
                e.preventDefault();
                flipCard();
                break;
            case "ArrowLeft":
                e.preventDefault();
                answerWith(false);
                break;
            case "ArrowRight":
                e.preventDefault();
                answerWith(true);
                break;
        }
    });

    // ----------------------------------------------------------
    // Animación de entrada de la tarjeta (slide-in)
    // Se ejecuta al cargar la página de cada tarjeta nueva
    // ----------------------------------------------------------
    card.classList.add("slide-in");
    card.addEventListener("animationend", () => {
        card.classList.remove("slide-in");
    }, { once: true });

});
