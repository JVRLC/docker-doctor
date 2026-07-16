import typer

from doctor.search import find_error


app = typer.Typer()


@app.callback()
def callback():
    pass


@app.command(name="explain")
def explain(code: int):

    error = find_error(code)

    if not error:
        print("Erreur inconnue")
        return


    print("\nDocker Doctor")
    print("----------------------")

    print(f"Exit Code : {error['code']}")
    print(f"Signal    : {error['name']}")

    print("\nCause:")
    for item in error["cause"]:
        print(f" - {item}")


    print("\nDiagnostic:")
    for item in error["diagnostic"]:
        print(f" $ {item}")


    print("\nSolution:")
    for item in error["solution"]:
        print(f" - {item}")



if __name__ == "__main__":
    app()