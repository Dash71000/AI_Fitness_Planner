import gradio as gr
import os
from openai import OpenAI

# Initialize client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def calculate_bmi(weight_kg: float, height_cm: float):
    height_m = height_cm / 100
    bmi = weight_kg / (height_m ** 2)

    if bmi < 18.5:
        category = "Underweight"
    elif bmi < 25:
        category = "Normal weight"
    elif bmi < 30:
        category = "Overweight"
    else:
        category = "Obese"

    return round(bmi, 1), category


def generate_plan(age, gender, height, weight, fitness_goal,
                  activity_level, diet_preference, budget, equipment):

    bmi, bmi_category = calculate_bmi(weight, height)
    bmi_result = f"**BMI: {bmi}** ({bmi_category})"

    prompt = f"""
Create a personalized weekly workout and diet plan:

User Profile:
Age: {age}
Gender: {gender}
Height: {height} cm
Weight: {weight} kg
BMI: {bmi} ({bmi_category})
Goal: {fitness_goal}
Activity: {activity_level}
Diet: {diet_preference}
Budget: ${budget}
Equipment: {equipment}

Instructions:
- Give 7-day workout plan
- Include sets, reps
- Give affordable meal plan
- Mention calories
Format with headings WORKOUT PLAN and DIET PLAN
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system",
                 "content": "You are a fitness coach and nutrition expert."},
                {"role": "user", "content": prompt}
            ]
        )

        full_response = response.choices[0].message.content

        if "DIET PLAN" in full_response:
            parts = full_response.split("DIET PLAN")
            workout_plan = parts[0].replace("WORKOUT PLAN", "").strip()
            diet_plan = "DIET PLAN" + parts[1]
        else:
            workout_plan = full_response
            diet_plan = "Diet plan included above."

        return bmi_result, workout_plan, diet_plan

    except Exception as e:
        return bmi_result, f"Error: {str(e)}", "Please try again."


# UI
with gr.Blocks(theme=gr.themes.Soft()) as app:
    gr.Markdown("# 🏋 AI Workout & Diet Planner")

    with gr.Row():
        with gr.Column():
            age = gr.Number(label="Age", value=22)
            gender = gr.Dropdown(["Male", "Female", "Other"])
            height = gr.Number(label="Height (cm)", value=170)
            weight = gr.Number(label="Weight (kg)", value=65)

            fitness_goal = gr.Dropdown(
                ["Weight Loss", "Muscle Gain", "Maintain Weight"])
            activity_level = gr.Dropdown(
                ["Sedentary", "Moderately Active", "Very Active"])
            diet_preference = gr.Dropdown(
                ["Vegetarian", "Non-Vegetarian", "Vegan"])
            budget = gr.Number(label="Daily Budget", value=30)
            equipment = gr.Textbox(
                label="Equipment", value="None")

            submit = gr.Button("Generate Plan")

        with gr.Column():
            bmi_out = gr.Markdown()
            workout_out = gr.Markdown()
            diet_out = gr.Markdown()

    submit.click(
        fn=generate_plan,
        inputs=[age, gender, height, weight, fitness_goal,
                activity_level, diet_preference, budget, equipment],
        outputs=[bmi_out, workout_out, diet_out]
    )

if __name__ == "__main__":
    app.launch()
