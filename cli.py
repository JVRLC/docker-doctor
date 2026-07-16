import typer

app = typer.Typer()

@app.command()
def search(query: str):
    print(f"Recherche : {query}")

@app.command()
def doctor():
    print("Docker Doctor")

def main():
    app()

if __name__ == "__main__":
    main()
