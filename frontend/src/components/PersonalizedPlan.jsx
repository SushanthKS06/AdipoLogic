import React from 'react';
import { ChefHat, Dumbbell, Lightbulb, ShieldAlert, Droplets, Flame, Clock } from 'lucide-react';

const mealLabels = {
    daily_calories: { label: '🔥 Daily Target', color: 'bg-red-50 border-red-200 text-red-700' },
    breakfast: { label: '🌅 Breakfast', color: 'bg-orange-50 border-orange-200' },
    mid_morning_snack: { label: '🍎 Mid-Morning', color: 'bg-yellow-50 border-yellow-200' },
    lunch: { label: '☀️ Lunch', color: 'bg-green-50 border-green-200' },
    afternoon_snack: { label: '🥜 Afternoon Snack', color: 'bg-teal-50 border-teal-200' },
    dinner: { label: '🌙 Dinner', color: 'bg-indigo-50 border-indigo-200' },
    snacks: { label: '🍪 Snacks', color: 'bg-pink-50 border-pink-200' },
    hydration: { label: '💧 Hydration', color: 'bg-cyan-50 border-cyan-200' },
};

const PersonalizedPlan = ({ plan }) => {
    const dietEntries = Object.entries(plan.diet_plan || {});
    const workout = plan.workout_plan || {};

    return (
        <div className="space-y-8 animate-in fade-in slide-in-from-bottom-8 duration-700">


            <div className="bg-white rounded-2xl shadow-lg border border-slate-100 overflow-hidden">
                <div className="bg-gradient-to-r from-emerald-500 to-teal-500 p-5 flex items-center gap-3 text-white">
                    <ChefHat size={28} />
                    <div>
                        <h3 className="text-xl font-bold">Nutrition Plan</h3>
                        <p className="text-emerald-100 text-sm">Personalized meals with portions & calories</p>
                    </div>
                </div>
                <div className="p-6 grid grid-cols-1 md:grid-cols-2 gap-4">
                    {dietEntries.map(([meal, desc]) => {
                        const meta = mealLabels[meal] || { label: meal.replace(/_/g, ' '), color: 'bg-slate-50 border-slate-200' };
                        return (
                            <div key={meal} className={`p-4 rounded-xl border ${meta.color}`}>
                                <span className="text-xs font-bold uppercase tracking-widest opacity-80">{meta.label}</span>
                                <p className="mt-2 text-slate-700 text-sm leading-relaxed">{desc}</p>
                            </div>
                        );
                    })}
                </div>
            </div>


            <div className="bg-white rounded-2xl shadow-lg border border-slate-100 overflow-hidden">
                <div className="bg-gradient-to-r from-blue-600 to-indigo-600 p-5 flex items-center gap-3 text-white">
                    <Dumbbell size={28} />
                    <div>
                        <h3 className="text-xl font-bold">Workout Routine</h3>
                        <p className="text-blue-100 text-sm">Progressive plan tailored to your fitness level</p>
                    </div>
                </div>
                <div className="p-6">

                    <div className="flex flex-wrap gap-3 mb-6">
                        <div className="bg-blue-50 px-4 py-2 rounded-lg text-blue-800 font-semibold text-sm flex items-center gap-2">
                            <Clock size={14} /> {workout.frequency || 'N/A'}
                        </div>
                        <div className="bg-blue-50 px-4 py-2 rounded-lg text-blue-800 font-semibold text-sm flex items-center gap-2">
                            <Flame size={14} /> {workout.duration || 'N/A'}
                        </div>
                    </div>


                    {workout.warm_up && (
                        <div className="mb-4 p-3 bg-amber-50 rounded-lg border border-amber-200 text-sm">
                            <span className="font-bold text-amber-700">🔥 Warm-up: </span>
                            <span className="text-amber-800">{workout.warm_up}</span>
                        </div>
                    )}


                    <h4 className="font-semibold text-slate-800 mb-4">Weekly Schedule</h4>
                    <div className="space-y-3">
                        {(workout.exercises || []).map((ex, idx) => (
                            <div key={idx} className="flex items-start gap-3 p-4 bg-slate-50 rounded-xl border border-slate-200 hover:bg-blue-50 hover:border-blue-200 transition-colors">
                                <div className="w-8 h-8 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center font-bold text-sm flex-shrink-0 mt-0.5">
                                    {idx + 1}
                                </div>
                                <span className="text-slate-700 text-sm leading-relaxed">{ex}</span>
                            </div>
                        ))}
                    </div>


                    {workout.cool_down && (
                        <div className="mt-4 p-3 bg-sky-50 rounded-lg border border-sky-200 text-sm">
                            <span className="font-bold text-sky-700">❄️ Cool-down: </span>
                            <span className="text-sky-800">{workout.cool_down}</span>
                        </div>
                    )}
                </div>
            </div>


            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                <div className="bg-white rounded-2xl shadow-lg border border-slate-100 overflow-hidden">
                    <div className="bg-gradient-to-r from-amber-400 to-orange-400 p-4 flex items-center gap-3 text-white">
                        <Lightbulb size={24} />
                        <h3 className="text-xl font-bold">Daily Nudges</h3>
                    </div>
                    <ul className="p-6 space-y-3">
                        {(plan.habit_nudges || []).map((nudge, idx) => (
                            <li key={idx} className="flex gap-3 items-start text-slate-700 text-sm">
                                <div className="mt-1.5 min-w-[8px] h-[8px] rounded-full bg-amber-400 flex-shrink-0"></div>
                                <span className="leading-relaxed">{nudge}</span>
                            </li>
                        ))}
                    </ul>
                </div>

                <div className="bg-white rounded-2xl shadow-lg border border-slate-100 overflow-hidden">
                    <div className="bg-gradient-to-r from-slate-700 to-slate-800 p-4 flex items-center gap-3 text-white">
                        <ShieldAlert size={24} />
                        <h3 className="text-xl font-bold">Safety First</h3>
                    </div>
                    <div className="p-6">
                        <p className="text-slate-600 text-sm italic border-l-4 border-slate-300 pl-4 py-2 leading-relaxed">
                            {plan.safety_disclaimer}
                        </p>
                    </div>
                </div>
            </div>

        </div>
    );
};

export default PersonalizedPlan;
