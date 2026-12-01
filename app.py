
import streamlit as st
import pulp
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Résolution de programmation linéaire",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Application de Programmation Linéaire")
st.write(
    "Résolution des problèmes de programmation linéaire "
    "par la méthode graphique et avec la bibliothèque PuLP."
)

menu = st.sidebar.selectbox(
    "Navigation",
    ["Accueil", "Résolution graphique", "Résolution exacte avec PuLP"]
)

if menu == "Accueil":
    st.header("Bienvenue !")
    st.markdown("""
    Cette application permet de :

    - Définir une fonction objectif.
    - Ajouter des contraintes.
    - Résoudre un problème de maximisation ou minimisation.
    - Visualiser graphiquement un problème à deux variables.
    - Obtenir une solution optimale avec PuLP et CBC.
    """)

elif menu == "Résolution graphique":
    st.header("Méthode graphique")

    st.info("Cette première version traite les problèmes à deux variables.")

    sens = st.selectbox("Objectif", ["Maximiser", "Minimiser"])

    col1, col2 = st.columns(2)

    with col1:
        cx = st.number_input("Coefficient de x dans Z", value=40.0)
    with col2:
        cy = st.number_input("Coefficient de y dans Z", value=30.0)

    st.subheader("Contraintes")

    a1 = st.number_input("Coefficient de x (contrainte 1)", value=2.0)
    b1 = st.number_input("Coefficient de y (contrainte 1)", value=1.0)
    c1 = st.number_input("Limite de la contrainte 1", value=100.0)

    a2 = st.number_input("Coefficient de x (contrainte 2)", value=1.0)
    b2 = st.number_input("Coefficient de y (contrainte 2)", value=2.0)
    c2 = st.number_input("Limite de la contrainte 2", value=80.0)

    if st.button("Tracer le graphique"):
        if a1 < 0 or b1 < 0 or a2 < 0 or b2 < 0 or c1 < 0 or c2 < 0:
            st.error("Cette version graphique nécessite des coefficients et limites positifs ou nuls.")
        elif a1 == 0 and b1 == 0 or a2 == 0 and b2 == 0:
            st.error("Chaque contrainte doit avoir au moins un coefficient non nul.")
        else:
            modele = pulp.LpProblem(
                "Probleme_Graphique",
                pulp.LpMaximize if sens == "Maximiser" else pulp.LpMinimize
            )

            x = pulp.LpVariable("x", lowBound=0)
            y = pulp.LpVariable("y", lowBound=0)

            modele += cx * x + cy * y
            modele += a1 * x + b1 * y <= c1
            modele += a2 * x + b2 * y <= c2

            try:
                solveur = pulp.COIN_CMD(
                    path=r"C:\Users\HP\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.12_qbz5n2kfra8p0\LocalCache\local-packages\Python312\site-packages\cbcbox\cbc_dist_avx2\bin\cbc.exe",
                    msg=False
                )
                modele.solve(solveur)

                if pulp.LpStatus[modele.status] != "Optimal":
                    st.error("Aucune solution optimale trouvée.")
                else:
                    xv = x.varValue
                    yv = y.varValue

                    st.success(
                        f"Solution optimale : x = {xv:.2f}, y = {yv:.2f}"
                    )
                    st.metric("Valeur optimale de Z", f"{pulp.value(modele.objective):.2f}")

                    fig, ax = plt.subplots()

                    xmax = max(10, xv * 1.5, c1 / a1 if a1 > 0 else 0,
                               c2 / a2 if a2 > 0 else 0)
                    ymax = max(10, yv * 1.5, c1 / b1 if b1 > 0 else 0,
                               c2 / b2 if b2 > 0 else 0)

                    X = np.linspace(0, xmax, 400)

                    for a, b, c, nom in [
                        (a1, b1, c1, "Contrainte 1"),
                        (a2, b2, c2, "Contrainte 2")
                    ]:
                        if b > 0:
                            Y = (c - a * X) / b
                            ax.plot(X, Y, label=nom)
                        else:
                            ax.axvline(c / a, label=nom)

                    ax.scatter([xv], [yv], color="red", s=80,
                               label="Solution optimale")

                    ax.set_xlim(0, xmax)
                    ax.set_ylim(0, ymax)
                    ax.set_xlabel("x")
                    ax.set_ylabel("y")
                    ax.set_title("Représentation des contraintes")
                    ax.grid(True)
                    ax.legend()

                    st.pyplot(fig)

            except Exception as e:
                st.error(f"Erreur lors de la résolution : {e}")

elif menu == "Résolution exacte avec PuLP":
    st.header("Résolution exacte avec PuLP")

    sens = st.selectbox(
        "Type d'objectif",
        ["Maximisation", "Minimisation"],
        key="sens_pulp"
    )

    cx = st.number_input("Coefficient de x", value=40.0, key="cx_pulp")
    cy = st.number_input("Coefficient de y", value=30.0, key="cy_pulp")

    st.subheader("Contraintes")

    a1 = st.number_input("a1", value=2.0)
    b1 = st.number_input("b1", value=1.0)
    c1 = st.number_input("c1", value=100.0)

    a2 = st.number_input("a2", value=1.0)
    b2 = st.number_input("b2", value=2.0)
    c2 = st.number_input("c2", value=80.0)

    if st.button("Résoudre avec PuLP"):
        modele = pulp.LpProblem(
            "Probleme_PL",
            pulp.LpMaximize if sens == "Maximisation" else pulp.LpMinimize
        )

        x = pulp.LpVariable("x", lowBound=0)
        y = pulp.LpVariable("y", lowBound=0)

        modele += cx * x + cy * y
        modele += a1 * x + b1 * y <= c1
        modele += a2 * x + b2 * y <= c2

        try:
            solveur = pulp.COIN_CMD(msg=False)
            modele.solve(solveur)

            statut = pulp.LpStatus[modele.status]

            st.write("**Statut :**", statut)

            if statut == "Optimal":
                st.success("Solution optimale trouvée !")
                st.metric("Valeur de x", f"{x.varValue:.2f}")
                st.metric("Valeur de y", f"{y.varValue:.2f}")
                st.metric("Valeur optimale de Z", f"{pulp.value(modele.objective):.2f}")
            else:
                st.warning("Le problème ne possède pas de solution optimale.")

        except Exception as e:
            st.error(f"Erreur du solveur : {e}")
