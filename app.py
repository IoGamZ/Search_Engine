from flask import Flask, render_template, request

from search import create_index, search

app = Flask(__name__, template_folder="template")


@app.get("/")
def home():
    return render_template("search.html")


@app.post("/results")
def results():
    query = request.form.get("query", "").strip()
    index, documents = create_index()
    matches = search(query, index, documents) if query else []
    return render_template("results.html", query=query, results=matches,
                           page_count=len(documents))


if __name__ == "__main__":
    app.run(debug=True)
