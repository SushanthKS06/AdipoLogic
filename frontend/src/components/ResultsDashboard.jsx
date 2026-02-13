import React, { useState, useMemo } from 'react';
import {
    Chart as ChartJS,
    ArcElement,
    Tooltip,
    Legend,
    RadialLinearScale,
    PointElement,
    LineElement,
    Filler,
    CategoryScale,
    LinearScale,
    BarElement,
} from 'chart.js';
import { Doughnut, Radar, Bar } from 'react-chartjs-2';
import { generatePlan } from '../api/client';
import { Loader2, Zap, AlertTriangle, FileText, Activity, Heart, TrendingUp } from 'lucide-react';

ChartJS.register(
    ArcElement, Tooltip, Legend, RadialLinearScale,
    PointElement, LineElement, Filler, CategoryScale,
    LinearScale, BarElement
);


const BMIGauge = ({ bmi }) => {
    const categories = [
        { label: 'Underweight', range: [0, 18.5], color: '#3B82F6' },
        { label: 'Normal', range: [18.5, 25], color: '#10B981' },
        { label: 'Overweight', range: [25, 30], color: '#F59E0B' },
        { label: 'Obese I', range: [30, 35], color: '#F97316' },
        { label: 'Obese II', range: [35, 40], color: '#EF4444' },
        { label: 'Obese III', range: [40, 60], color: '#991B1B' },
    ];

    const currentCategory = categories.find(c => bmi >= c.range[0] && bmi < c.range[1]) || categories[categories.length - 1];
    const clampedBmi = Math.min(Math.max(bmi, 10), 55);
    const percentage = ((clampedBmi - 10) / (55 - 10)) * 100;
    const needleAngle = -90 + (percentage / 100) * 180;

    return (
        <div className="flex flex-col items-center">
            <div className="relative w-64 h-36 overflow-hidden">
                <svg viewBox="0 0 200 110" className="w-full h-full">
                    <defs>
                        <linearGradient id="gaugeGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stopColor="#3B82F6" />
                            <stop offset="20%" stopColor="#10B981" />
                            <stop offset="40%" stopColor="#F59E0B" />
                            <stop offset="60%" stopColor="#F97316" />
                            <stop offset="80%" stopColor="#EF4444" />
                            <stop offset="100%" stopColor="#991B1B" />
                        </linearGradient>
                    </defs>
                    <path d="M 15 100 A 85 85 0 0 1 185 100" fill="none" stroke="#E2E8F0" strokeWidth="14" strokeLinecap="round" />
                    <path d="M 15 100 A 85 85 0 0 1 185 100" fill="none" stroke="url(#gaugeGradient)" strokeWidth="14" strokeLinecap="round" />
                    <g transform={`rotate(${needleAngle}, 100, 100)`}>
                        <line x1="100" y1="100" x2="100" y2="25" stroke="#1E293B" strokeWidth="3" strokeLinecap="round" />
                        <circle cx="100" cy="100" r="6" fill="#1E293B" />
                        <circle cx="100" cy="100" r="3" fill="white" />
                    </g>
                    <text x="8" y="108" fontSize="8" fill="#94A3B8" textAnchor="start">10</text>
                    <text x="192" y="108" fontSize="8" fill="#94A3B8" textAnchor="end">55</text>
                </svg>
            </div>
            <div className="text-center -mt-2">
                <span className="text-4xl font-black" style={{ color: currentCategory.color }}>{bmi.toFixed(1)}</span>
                <div className="text-sm font-semibold mt-1 px-3 py-1 rounded-full" style={{ backgroundColor: currentCategory.color + '20', color: currentCategory.color }}>
                    {currentCategory.label}
                </div>
            </div>
        </div>
    );
};


const RiskMeter = ({ score }) => {
    const pct = Math.round(score * 100);
    const color = score > 0.7 ? '#EF4444' : score > 0.4 ? '#F59E0B' : '#10B981';
    const label = score > 0.7 ? 'High Risk' : score > 0.4 ? 'Moderate' : 'Low Risk';

    const radius = 54;
    const circumference = 2 * Math.PI * radius;
    const dashOffset = circumference - (score * circumference);

    return (
        <div className="flex flex-col items-center">
            <div className="relative w-36 h-36">
                <svg className="w-full h-full -rotate-90" viewBox="0 0 120 120">
                    <circle cx="60" cy="60" r={radius} fill="none" stroke="#E2E8F0" strokeWidth="10" />
                    <circle cx="60" cy="60" r={radius} fill="none" stroke={color} strokeWidth="10"
                        strokeLinecap="round" strokeDasharray={circumference} strokeDashoffset={dashOffset}
                        style={{ transition: 'stroke-dashoffset 1s ease-out' }} />
                </svg>
                <div className="absolute inset-0 flex flex-col items-center justify-center">
                    <span className="text-3xl font-black" style={{ color }}>{pct}%</span>
                </div>
            </div>
            <div className="text-sm font-bold mt-2 px-3 py-1 rounded-full" style={{ backgroundColor: color + '20', color }}>
                {label}
            </div>
        </div>
    );
};


const ResultsDashboard = ({ data, onPlanGenerated }) => {
    const [loading, setLoading] = useState(false);
    const [personalization, setPersonalization] = useState({
        food_type: 'Any',
        user_preferences: '',
        time_available: '30 mins/day',
        allergies: '',
    });

    const generate = async () => {
        setLoading(true);
        try {
            const plan = await generatePlan({
                assessment_id: data.assessment_id,
                ...personalization
            });
            onPlanGenerated(plan);
        } catch (e) {
            alert("Failed to generate plan. Please try again.");
        } finally {
            setLoading(false);
        }
    };


    const shapFeatures = useMemo(() => {
        if (!data.top_features) return [];
        return data.top_features.map(f => {
            if (typeof f === 'object' && f.name) return f;

            // Fallback: parse "BMI: 0.45" string format
            const parts = f.split(': ');
            return { name: parts[0], value: parseFloat(parts[1]) || 0 };
        });
    }, [data.top_features]);


    const shapBarData = {
        labels: shapFeatures.map(f => f.name),
        datasets: [{
            label: 'SHAP Impact',
            data: shapFeatures.map(f => Math.abs(f.value)),
            backgroundColor: shapFeatures.map(f => f.value >= 0 ? 'rgba(239, 68, 68, 0.7)' : 'rgba(59, 130, 246, 0.7)'),
            borderColor: shapFeatures.map(f => f.value >= 0 ? '#EF4444' : '#3B82F6'),
            borderWidth: 1,
            borderRadius: 6,
        }],
    };

    const shapBarOptions = {
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { display: false },
            tooltip: {
                callbacks: {
                    label: (ctx) => {
                        const feat = shapFeatures[ctx.dataIndex];
                        return `${feat.value >= 0 ? '↑ Increases' : '↓ Decreases'} risk by ${Math.abs(feat.value).toFixed(4)}`;
                    }
                }
            }
        },
        scales: {
            x: {
                title: { display: true, text: 'Absolute SHAP Value', font: { size: 11 } },
                grid: { color: '#F1F5F9' },
            },
            y: {
                grid: { display: false },
                ticks: { font: { size: 12, weight: 'bold' } },
            }
        },
    };


    const classColors = [
        '#3B82F6', '#10B981', '#F59E0B', '#F97316',
        '#EF4444', '#DC2626', '#991B1B',
    ];
    const probLabels = Object.keys(data.class_probabilities).map(k => k.replace(/_/g, ' '));
    const probValues = Object.values(data.class_probabilities);

    const probDoughnutData = {
        labels: probLabels,
        datasets: [{
            data: probValues,
            backgroundColor: classColors.map(c => c + '33'),
            borderColor: classColors,
            borderWidth: 2,
            hoverOffset: 8,
        }],
    };

    const probDoughnutOptions = {
        responsive: true,
        plugins: {
            legend: { position: 'bottom', labels: { boxWidth: 12, padding: 8, font: { size: 10 } } },
            tooltip: {
                callbacks: {
                    label: (ctx) => `${ctx.label}: ${(ctx.parsed * 100).toFixed(1)}%`
                }
            }
        },
        cutout: '65%',
    };


    const probBarData = {
        labels: probLabels,
        datasets: [{
            label: 'Probability',
            data: probValues.map(v => (v * 100)),
            backgroundColor: classColors.map(c => c + '55'),
            borderColor: classColors,
            borderWidth: 1,
            borderRadius: 4,
        }],
    };

    const probBarOptions = {
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: { display: false },
            tooltip: {
                callbacks: { label: (ctx) => `${ctx.parsed.x.toFixed(1)}%` }
            }
        },
        scales: {
            x: {
                max: 100,
                title: { display: true, text: 'Probability (%)', font: { size: 11 } },
                grid: { color: '#F1F5F9' },
            },
            y: {
                grid: { display: false },
                ticks: { font: { size: 10 } },
            }
        },
    };

    const riskColor = data.risk_score > 0.7 ? 'text-red-600' : data.risk_score > 0.4 ? 'text-orange-500' : 'text-green-600';

    return (
        <div className="space-y-8 animate-in fade-in duration-500 slide-in-from-bottom-4">

            {/* Row 1: Header Card */}
            <div className="bg-white p-8 rounded-2xl shadow-xl border border-slate-100">
                <div className="flex flex-col md:flex-row items-center justify-between gap-8">
                    <div className="flex-1">
                        <span className="text-xs font-semibold uppercase tracking-widest text-slate-400">Predicted Classification</span>
                        <h2 className={`text-4xl font-extrabold mt-2 ${riskColor}`}>
                            {data.predicted_class.replace(/_/g, ' ')}
                        </h2>
                        <div className="mt-6 p-4 bg-blue-50 text-blue-800 rounded-xl text-sm border border-blue-100">
                            <strong>AI Explanation:</strong> {data.explanation}
                        </div>
                    </div>
                </div>
            </div>

            {/* Row 2: BMI Gauge + Risk Meter + Top Factors */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                {/* BMI Gauge */}
                <div className="bg-white p-6 rounded-2xl shadow-lg border border-slate-100 flex flex-col items-center">
                    <div className="flex items-center gap-2 mb-4">
                        <Activity size={20} className="text-blue-600" />
                        <h3 className="text-lg font-bold text-slate-800">Body Mass Index</h3>
                    </div>
                    <BMIGauge bmi={data.bmi} />
                </div>

                {/* Risk Score Radial */}
                <div className="bg-white p-6 rounded-2xl shadow-lg border border-slate-100 flex flex-col items-center">
                    <div className="flex items-center gap-2 mb-4">
                        <Heart size={20} className="text-red-500" />
                        <h3 className="text-lg font-bold text-slate-800">Health Risk Score</h3>
                    </div>
                    <RiskMeter score={data.risk_score} />
                    <p className="text-xs text-slate-400 mt-3 text-center">Probability of overweight or obesity classification</p>
                </div>

                {/* Top Contributing Factors */}
                <div className="bg-white p-6 rounded-2xl shadow-lg border border-slate-100">
                    <div className="flex items-center gap-2 mb-4">
                        <TrendingUp size={20} className="text-purple-600" />
                        <h3 className="text-lg font-bold text-slate-800">Top Risk Factors</h3>
                    </div>
                    <div className="space-y-3">
                        {shapFeatures.slice(0, 5).map((feature, idx) => (
                            <div key={idx} className="flex items-center gap-3">
                                <div className={`w-8 h-8 rounded-lg flex items-center justify-center text-xs font-bold text-white ${feature.value >= 0 ? 'bg-red-500' : 'bg-blue-500'}`}>
                                    {feature.value >= 0 ? '↑' : '↓'}
                                </div>
                                <div className="flex-1">
                                    <div className="text-sm font-semibold text-slate-700">{feature.name}</div>
                                    <div className="w-full bg-slate-100 rounded-full h-1.5 mt-1">
                                        <div
                                            className={`h-1.5 rounded-full ${feature.value >= 0 ? 'bg-red-400' : 'bg-blue-400'}`}
                                            style={{ width: `${Math.min(Math.abs(feature.value) / (Math.abs(shapFeatures[0]?.value) || 1) * 100, 100)}%` }}
                                        ></div>
                                    </div>
                                </div>
                                <span className="text-xs font-mono text-slate-500">{feature.value.toFixed(3)}</span>
                            </div>
                        ))}
                    </div>
                </div>
            </div>

            {/* Row 3: SHAP Bar Chart + Probability Charts */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* SHAP Feature Importance */}
                <div className="bg-white p-6 rounded-2xl shadow-lg border border-slate-100">
                    <h3 className="text-lg font-bold text-slate-800 mb-2">SHAP Feature Importance</h3>
                    <p className="text-xs text-slate-400 mb-4">
                        <span className="inline-block w-3 h-3 rounded bg-red-500 mr-1"></span> Increases risk
                        <span className="inline-block w-3 h-3 rounded bg-blue-500 ml-3 mr-1"></span> Decreases risk
                    </p>
                    <div style={{ height: `${Math.max(shapFeatures.length * 40, 200)}px` }}>
                        <Bar data={shapBarData} options={shapBarOptions} />
                    </div>
                </div>

                {/* Probability Distribution */}
                <div className="bg-white p-6 rounded-2xl shadow-lg border border-slate-100">
                    <h3 className="text-lg font-bold text-slate-800 mb-4">Class Probability Distribution</h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div className="flex items-center justify-center">
                            <div className="w-48 h-48">
                                <Doughnut data={probDoughnutData} options={probDoughnutOptions} />
                            </div>
                        </div>
                        <div style={{ height: '250px' }}>
                            <Bar data={probBarData} options={probBarOptions} />
                        </div>
                    </div>
                </div>
            </div>

            {/* Row 4: Personalization Form */}
            <div className="bg-gradient-to-br from-indigo-600 to-purple-700 p-8 rounded-2xl shadow-xl text-white">
                <div className="flex items-center gap-3 mb-6">
                    <Zap className="text-yellow-300" size={28} />
                    <h3 className="text-2xl font-bold">Generate Your Plan</h3>
                </div>
                <p className="mb-6 text-indigo-100">
                    Unlock your personalized roadmap to better health. Our AI will curate a diet and workout plan based on your unique profile and preferences.
                </p>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
                    <div>
                        <label className="block text-xs font-medium uppercase tracking-wider text-indigo-200 mb-1">Diet Preference</label>
                        <select
                            className="w-full bg-indigo-800/50 border border-indigo-400/30 rounded-lg p-2.5 text-white focus:ring-2 focus:ring-white outline-none"
                            value={personalization.food_type}
                            onChange={e => setPersonalization({ ...personalization, food_type: e.target.value })}
                        >
                            <option value="Any">Any</option>
                            <option value="Veg">Vegetarian</option>
                            <option value="Non-Veg">Non-Vegetarian</option>
                            <option value="Vegan">Vegan</option>
                        </select>
                    </div>
                    <div>
                        <label className="block text-xs font-medium uppercase tracking-wider text-indigo-200 mb-1">Exercise Time</label>
                        <select
                            className="w-full bg-indigo-800/50 border border-indigo-400/30 rounded-lg p-2.5 text-white focus:ring-2 focus:ring-white outline-none"
                            value={personalization.time_available}
                            onChange={e => setPersonalization({ ...personalization, time_available: e.target.value })}
                        >
                            <option value="15 mins/day">15 mins/day</option>
                            <option value="30 mins/day">30 mins/day</option>
                            <option value="45 mins/day">45 mins/day</option>
                            <option value="60 mins/day">60 mins/day</option>
                        </select>
                    </div>
                    <div>
                        <label className="block text-xs font-medium uppercase tracking-wider text-indigo-200 mb-1">Allergies / Restrictions</label>
                        <input
                            type="text"
                            placeholder="e.g. Peanuts, Dairy, Gluten"
                            className="w-full bg-indigo-800/50 border border-indigo-400/30 rounded-lg p-2.5 text-white focus:ring-2 focus:ring-white outline-none placeholder-indigo-300"
                            value={personalization.allergies}
                            onChange={e => setPersonalization({ ...personalization, allergies: e.target.value })}
                        />
                    </div>
                    <div>
                        <label className="block text-xs font-medium uppercase tracking-wider text-indigo-200 mb-1">Additional Preferences</label>
                        <input
                            type="text"
                            placeholder="e.g. Low-carb, High protein"
                            className="w-full bg-indigo-800/50 border border-indigo-400/30 rounded-lg p-2.5 text-white focus:ring-2 focus:ring-white outline-none placeholder-indigo-300"
                            value={personalization.user_preferences}
                            onChange={e => setPersonalization({ ...personalization, user_preferences: e.target.value })}
                        />
                    </div>
                </div>

                <button
                    onClick={generate}
                    disabled={loading}
                    className="w-full bg-white text-indigo-600 py-3 rounded-lg font-bold shadow-lg hover:shadow-xl hover:bg-indigo-50 transition-all flex items-center justify-center gap-2"
                >
                    {loading ? <Loader2 className="animate-spin" /> : <FileText />}
                    {loading ? 'Designing Plan...' : 'Generate My Plan'}
                </button>
            </div>
        </div>
    );
};

export default ResultsDashboard;
