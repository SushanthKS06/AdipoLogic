import json
import logging
from groq import Groq
from app.core.config import settings
from app.schemas.input import PersonalizationInput

logger = logging.getLogger(__name__)

DETAILED_PROMPT = """
You are an expert certified nutritionist and fitness coach with 15+ years of experience.
Create a HIGHLY DETAILED, PERSONALIZED weekly diet and workout plan.

**User Health Profile:**
- BMI: {bmi:.2f}
- Obesity Classification: {predicted_class}
- Health Risk Score: {risk_score:.2f} (0=low, 1=high)
- Top Risk Factors: {top_features}

**User Preferences:**
- Dietary Preference: {food_type}
- Allergies/Restrictions: {allergies}
- Time Available for Exercise: {time_available}
- Budget: {budget}
- Additional Notes: {user_preferences}

**INSTRUCTIONS:**
Generate a comprehensive, actionable plan. Be SPECIFIC with portions, calories, and exercise reps/sets.

Return ONLY valid JSON in this EXACT format:
{{
    "diet_plan": {{
        "daily_calories": "e.g. 1800-2000 kcal",
        "breakfast": "Detailed meal with portions, e.g. '2 eggs scrambled + 1 slice whole wheat toast + 1/2 avocado + green tea (350 kcal)'",
        "mid_morning_snack": "e.g. '1 medium apple + 10 almonds (200 kcal)'",
        "lunch": "Detailed meal with portions, e.g. 'Grilled chicken breast (150g) + brown rice (1 cup) + steamed broccoli (1 cup) + olive oil dressing (550 kcal)'",
        "afternoon_snack": "e.g. 'Greek yogurt (150g) + mixed berries (180 kcal)'",
        "dinner": "Detailed meal with portions, e.g. 'Baked salmon (120g) + quinoa (3/4 cup) + roasted vegetables (450 kcal)'",
        "hydration": "e.g. '8-10 glasses of water, 2 cups green tea'"
    }},
    "workout_plan": {{
        "frequency": "e.g. '5 days/week (Mon-Fri), 2 rest days'",
        "exercises": [
            "Day 1: 30 min brisk walking + 15 min bodyweight squats (3x12) and lunges (3x10 each leg)",
            "Day 2: 20 min cycling + 15 min upper body (push-ups 3x10, dumbbell rows 3x12)",
            "Day 3: 30 min swimming or yoga for active recovery",
            "Day 4: 25 min jogging + 15 min core (planks 3x30s, bicycle crunches 3x15)",
            "Day 5: 30 min full body circuit (jumping jacks, mountain climbers, burpees - 3 rounds)"
        ],
        "duration": "30-45 mins per session",
        "warm_up": "5 min light stretching and joint rotations",
        "cool_down": "5 min static stretching"
    }},
    "habit_nudges": [
        "Track your meals daily using a food diary or app",
        "Take a 10-minute walk after each meal to aid digestion",
        "Replace sugary drinks with water or herbal tea",
        "Sleep 7-8 hours per night - poor sleep increases hunger hormones",
        "Practice mindful eating: chew slowly, avoid screens during meals",
        "Prep meals on Sunday to avoid unhealthy weekday choices",
        "Set phone reminders to drink water every 2 hours"
    ],
    "safety_disclaimer": "This plan is for informational purposes only and does not constitute medical advice. Consult your healthcare provider before starting any new diet or exercise program, especially if you have pre-existing conditions."
}}

**CRITICAL RULES:**
1. DO NOT diagnose any medical conditions.
2. Adjust workout intensity based on BMI: High BMI (>35) = low-impact only, Moderate BMI (25-35) = moderate intensity, Normal BMI = full range.
3. Be SPECIFIC about portions (grams, cups, pieces) and approximate calories.
4. Include warm-up and cool-down in workout plans.
5. Return ONLY the JSON, no markdown, no explanation.
"""


def _get_fallback_plan(bmi: float, predicted_class: str, risk_score: float, food_type: str = "Any"):
    if bmi >= 35:


        plan = {
            "diet_plan": {
                "daily_calories": "1500-1800 kcal",
                "breakfast": "Greek yogurt (150g) with mixed berries (1/2 cup) + 1 tbsp chia seeds + green tea (300 kcal)" if not is_veg else "Oatmeal (1 cup) with banana slices + 1 tbsp flaxseed + almond milk (320 kcal)",
                "mid_morning_snack": "1 medium apple + 8 almonds (180 kcal)",
                "lunch": "Grilled chicken breast (150g) + mixed green salad + quinoa (3/4 cup) + lemon olive oil dressing (500 kcal)" if not is_veg else "Lentil soup (1.5 cups) + whole wheat roti (1) + cucumber raita (480 kcal)",
                "afternoon_snack": "Carrot and cucumber sticks (1 cup) with hummus (2 tbsp) (150 kcal)",
                "dinner": "Baked fish (120g) + steamed broccoli (1 cup) + sweet potato (1 medium) (450 kcal)" if not is_veg else "Tofu stir-fry (200g) with mixed vegetables + brown rice (3/4 cup) (440 kcal)",
                "hydration": "10+ glasses of water daily, 2-3 cups green tea, avoid sugary beverages"
            },
            "workout_plan": {
                "frequency": "5 days/week with 2 rest days",
                "exercises": [
                    "Day 1: 30 min walking at moderate pace on flat surface",
                    "Day 2: 20 min water aerobics or swimming (low joint impact)",
                    "Day 3: 25 min seated/chair exercises + gentle stretching",
                    "Day 4: 30 min walking + 10 min wall push-ups (3x8) and seated leg raises (3x10)",
                    "Day 5: 20 min stationary cycling (low resistance) + 10 min yoga"
                ],
                "duration": "20-30 mins per session",
                "warm_up": "5 min gentle joint rotations and light marching in place",
                "cool_down": "5-10 min slow walking and deep breathing exercises"
            },
            "habit_nudges": [
                "Start a food journal — write down everything you eat for 7 days",
                "Replace one sugary drink per day with water or herbal tea",
                "Take a 10-minute walk after dinner every evening",
                "Use smaller plates to naturally control portion sizes",
                "Sleep 7-8 hours per night — poor sleep triggers hunger hormones",
                "Set 3 realistic mini-goals this week (e.g., 'walk 15 min daily')",
                "Practice deep breathing for 5 minutes when stressed instead of snacking"
            ],
            "safety_disclaimer": "⚠️ This plan is for informational purposes only and does NOT constitute medical advice. Given your BMI level, please consult a healthcare professional before starting any exercise program. High-impact activities have been excluded for your safety."
        }
    elif bmi >= 25:

        plan = {
            "diet_plan": {
                "daily_calories": "1800-2100 kcal",
                "breakfast": "2 eggs scrambled with spinach + 1 slice whole wheat toast + 1/2 avocado + black coffee (400 kcal)" if not is_veg else "Moong dal chilla (2) with mint chutney + 1 glass buttermilk (380 kcal)",
                "mid_morning_snack": "Mixed nuts (20g) + 1 banana (200 kcal)",
                "lunch": "Grilled chicken wrap with whole wheat tortilla + veggies + tzatziki (550 kcal)" if not is_veg else "Rajma curry (1 cup) + brown rice (1 cup) + mixed salad (520 kcal)",
                "afternoon_snack": "Greek yogurt (150g) + 1 tbsp honey + walnuts (5) (220 kcal)",
                "dinner": "Grilled salmon (150g) + roasted vegetables (broccoli, bell peppers, zucchini) + mashed sweet potato (500 kcal)" if not is_veg else "Paneer tikka (150g) + whole wheat roti (1) + palak dal (1 cup) (490 kcal)",
                "hydration": "8-10 glasses of water, 1-2 cups green tea, 1 glass warm lemon water in morning"
            },
            "workout_plan": {
                "frequency": "5 days/week (Mon, Tue, Thu, Fri, Sat), rest Wed & Sun",
                "exercises": [
                    "Day 1: 30 min brisk walking + bodyweight squats (3x15) + lunges (3x12 each leg)",
                    "Day 2: 25 min cycling + push-ups (3x10) + dumbbell rows (3x12) + plank (3x30s)",
                    "Day 3: REST — light stretching or gentle yoga",
                    "Day 4: 30 min jogging/walking intervals (2 min jog, 1 min walk) + core work",
                    "Day 5: 20 min jump rope + full body circuit (mountain climbers, burpees, high knees — 3 rounds)",
                    "Day 6: 40 min hiking, swimming, or recreational sports",
                    "Day 7: REST"
                ],
                "duration": "30-45 mins per session",
                "warm_up": "5 min dynamic stretching (arm circles, leg swings, hip rotations)",
                "cool_down": "5 min static stretches focusing on worked muscle groups"
            },
            "habit_nudges": [
                "Track calories for the first 2 weeks to build awareness of portions",
                "Replace refined carbs with whole grains (white rice → brown rice, white bread → whole wheat)",
                "Walk at least 8,000 steps daily — use your phone's step counter",
                "Eat protein with every meal to stay fuller longer",
                "Prep healthy snacks on Sunday (cut veggies, boil eggs, portion nuts)",
                "Limit screen time to 1 hour before bed for better sleep quality",
                "Find an accountability partner or join a fitness community"
            ],
            "safety_disclaimer": "⚠️ This plan is for informational purposes only. It is NOT medical advice. Consult a healthcare professional before making significant dietary or exercise changes. Listen to your body and stop if you experience pain or dizziness."
        }
    else:

        plan = {
            "diet_plan": {
                "daily_calories": "2000-2400 kcal",
                "breakfast": "Overnight oats with protein powder (1 scoop) + banana + peanut butter (1 tbsp) + almond milk (450 kcal)",
                "mid_morning_snack": "Trail mix (30g) + 1 orange (220 kcal)",
                "lunch": "Turkey and avocado sandwich on whole grain bread + side salad + fruit (600 kcal)" if not is_veg else "Chickpea Buddha bowl with quinoa, roasted veggies, tahini dressing (580 kcal)",
                "afternoon_snack": "Protein smoothie (banana + berries + Greek yogurt + milk) (250 kcal)",
                "dinner": "Lean steak (150g) + baked potato + steamed asparagus + olive oil (550 kcal)" if not is_veg else "Stuffed bell peppers with rice, beans, and cheese + mixed greens (530 kcal)",
                "hydration": "8 glasses of water, 1-2 cups herbal tea, post-workout electrolytes"
            },
            "workout_plan": {
                "frequency": "5-6 days/week with progressive overload",
                "exercises": [
                    "Day 1: Upper body strength (bench press 4x8, rows 4x10, shoulder press 3x10, bicep curls 3x12)",
                    "Day 2: 30 min HIIT cardio (sprints, burpees, box jumps — 30s on, 30s off)",
                    "Day 3: Lower body (squats 4x10, deadlifts 4x8, leg press 3x12, calf raises 3x15)",
                    "Day 4: Active recovery — 30 min yoga or light swimming",
                    "Day 5: Full body circuit training (kettlebell swings, pull-ups, push-ups, lunges — 4 rounds)",
                    "Day 6: Outdoor activity (hiking, cycling, sports for 45-60 min)"
                ],
                "duration": "45-60 mins per session",
                "warm_up": "5-10 min dynamic warm-up (jumping jacks, high knees, arm circles)",
                "cool_down": "5-10 min foam rolling and static stretching"
            },
            "habit_nudges": [
                "Focus on progressive overload — increase weights or reps each week",
                "Eat within 30 minutes after workout for optimal recovery",
                "Maintain a consistent sleep schedule (same bedtime/wake time)",
                "Practice stress management — meditation, journaling, or hobbies",
                "Take rest days seriously — muscles grow during recovery",
                "Stay socially active — exercise with friends for motivation",
                "Review your goals monthly and adjust plans accordingly"
            ],
            "safety_disclaimer": "⚠️ This plan is for informational and motivational purposes only. It does NOT constitute medical advice. Continue regular health check-ups and consult professionals for personalized medical guidance."
        }

    return plan


class LLMService:
    def __init__(self):
        try:
            if settings.GROQ_API_KEY and settings.GROQ_API_KEY != "your_groq_api_key_here":
                self.client = Groq(api_key=settings.GROQ_API_KEY)
                self.available = True
            else:
                self.client = None
                self.available = False
                logger.warning("Groq API key not configured. Using curated fallback plans.")
        except Exception as e:
            self.client = None
            self.available = False
            logger.error(f"Failed to initialize Groq client: {e}")

    def generate_plan(self, input_data: PersonalizationInput, prediction_data: dict) -> dict:
        bmi = prediction_data.get('bmi', 25.0)
        predicted_class = prediction_data.get('predicted_class', 'Unknown')
        risk_score = prediction_data.get('risk_score', 0.5)
        top_features = prediction_data.get('top_features', [])

        if not self.available:
            logger.info("Using curated fallback plan (no API key).")
            return _get_fallback_plan(bmi, predicted_class, risk_score, input_data.food_type)

        prompt = DETAILED_PROMPT.format(
            bmi=bmi,
            predicted_class=predicted_class,
            risk_score=risk_score,
            top_features=top_features,
            food_type=input_data.food_type or "Any",
            allergies=input_data.allergies or "None",
            time_available=input_data.time_available or "30 mins/day",
            budget=input_data.budget or "Moderate",
            user_preferences=input_data.user_preferences or "None"
        )

        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert certified nutritionist and fitness coach. Return ONLY valid JSON. Be specific with portions, calories, and exercise details."
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                model="llama-3.3-70b-versatile",
                temperature=0.6,
                max_tokens=2000,
                response_format={"type": "json_object"},
            )

            response_content = chat_completion.choices[0].message.content
            logger.info(f"LLM Response received ({len(response_content)} chars)")

            data = json.loads(response_content)

            # Validate essential keys exist
            required_keys = ["diet_plan", "workout_plan", "habit_nudges", "safety_disclaimer"]
            for key in required_keys:
                if key not in data:
                    raise ValueError(f"Missing key in LLM response: {key}")

            return data

        except Exception as e:
            logger.error(f"Groq API error: {e}. Using curated fallback plan.")
            return _get_fallback_plan(bmi, predicted_class, risk_score, input_data.food_type)


llm_service = LLMService()
