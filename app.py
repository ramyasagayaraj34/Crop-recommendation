from flask import Flask, render_template, request
import pandas as pd

app = Flask(__name__)

# Load datasets
crop_df = pd.read_csv("crop_ml.csv")
details_df = pd.read_csv("crop_details.csv")
irrigation_df = pd.read_csv("irrigation.csv")
guidance_df = pd.read_csv("guidance.csv")


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/recommend", methods=["GET", "POST"])
def recommend():
    result = None

    if request.method == "POST":
        soil = request.form["soil"]
        n = int(request.form["nitrogen"])
        p = int(request.form["phosphorous"])
        k = int(request.form["potassium"])

        filtered = crop_df[crop_df["Soil Type"] == soil]

        if not filtered.empty:
            row = filtered.iloc[0]
            result = {
                "crop": row["Crop Type"],
                "fertilizer": row["Fertilizer Name"]
            }

    return render_template("recommend.html", result=result)


@app.route("/details", methods=["GET", "POST"])
def details():
    crops = details_df["Crop"].unique().tolist()
    crop_detail = None
    selected_crop = None

    if request.method == "POST":
        selected_crop = request.form["crop"]
        row = details_df[details_df["Crop"] == selected_crop]

        if not row.empty:
            crop_detail = row.iloc[0].to_dict()

    return render_template(
        "details.html",
        crops=crops,
        crop_detail=crop_detail,
        selected_crop=selected_crop
    )


@app.route("/irrigation", methods=["GET", "POST"])
def irrigation():
    selected_crop = None
    temperature = ""
    moisture = ""
    output = None

    crops = ["Cotton"]  # Only option

    if request.method == "POST":
        selected_crop = request.form.get("crop")
        temperature = request.form.get("temperature")
        moisture = request.form.get("moisture")

        # Convert to numbers safely
        try:
            temp_val = float(temperature)
            moist_val = float(moisture)
        except:
            temp_val = None
            moist_val = None

        if temp_val is not None and moist_val is not None:
            # Read CSV
            df = pd.read_csv("irrigation.csv")  # Make sure irrigation.csv is in the same folder as app.py

            filtered = df[df["crop"].str.lower() == selected_crop.lower()]

            # Find the nearest match based on temp & moisture
            filtered["score"] = abs(filtered["temp"] - temp_val) + abs(filtered["moisture"] - moist_val)

            nearest = filtered.loc[filtered["score"].idxmin()]

            if nearest["pump"] == 1:
                output = "Yes, irrigation is needed"
            else:
                output = "No irrigation needed"

    return render_template(
        "irrigation.html",
        crops=crops,
        selected_crop=selected_crop,
        temperature=temperature,
        moisture=moisture,
        output=output
    )


@app.route("/guidance", methods=["GET", "POST"])
def guidance():
    # Default values
    selected_crop = None
    selected_terrain = None
    selected_month = None
    output = None

    # For select options
    crops = sorted(guidance_df["Crop Name"].unique())
    terrains = sorted(guidance_df["Terrain"].unique())
    months = ["January","February","March","April","May","June","July","August","September","October","November","December"]

    if request.method == "POST":
        selected_crop = request.form.get("crop")
        selected_terrain = request.form.get("terrain")
        selected_month = request.form.get("month")

        # Filter the CSV
        filtered = guidance_df[
            (guidance_df["Crop Name"] == selected_crop) &
            (guidance_df["Terrain"] == selected_terrain) &
            (guidance_df["Planting Month"] == selected_month)
        ]

        if not filtered.empty:
            output = {
                "Yield Expectation": filtered.iloc[0]["Yield Expectation"],
                "Expected Harvest": filtered.iloc[0]["Expected Harvest"]
            }

    return render_template(
        "guidance.html",
        crops=crops,
        terrains=terrains,
        months=months,
        selected_crop=selected_crop,
        selected_terrain=selected_terrain,
        selected_month=selected_month,
        output=output
    )


@app.route("/about")
def about():
    return render_template("about.html")



if __name__ == "__main__":
    app.run(debug=True)