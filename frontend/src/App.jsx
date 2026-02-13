import React, { useState } from 'react';
import InputForm from './components/InputForm';
import ResultsDashboard from './components/ResultsDashboard';
import PersonalizedPlan from './components/PersonalizedPlan';
import FeedbackForm from './components/FeedbackForm';
import { Activity } from 'lucide-react';

function App() {
    const [predictionData, setPredictionData] = useState(null);
    const [planData, setPlanData] = useState(null);

    return (
        <div className="min-h-screen bg-slate-50 font-sans text-slate-900">

            <header className="bg-white shadow-sm sticky top-0 z-50">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <div className="bg-blue-600 p-2 rounded-lg text-white">
                            <Activity size={24} />
                        </div>
                        <h1 className="text-xl font-bold text-slate-800 tracking-tight">Obesity Risk Tracker</h1>
                    </div>
                    <nav className="hidden md:flex gap-6 text-sm font-medium text-slate-500">
                        <a href="#" className="hover:text-blue-600 transition-colors">Risk Analysis</a>
                        <a href="#" className="hover:text-blue-600 transition-colors">My Plan</a>
                        <a href="#" className="hover:text-blue-600 transition-colors">History</a>
                    </nav>
                </div>
            </header>

            <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-12">

                {!predictionData && (
                    <div className="text-center py-10 max-w-2xl mx-auto">
                        <h2 className="text-4xl font-extrabold text-slate-900 mb-4 bg-clip-text text-transparent bg-gradient-to-r from-blue-600 to-indigo-600">
                            Understand Your Health Risk
                        </h2>
                        <p className="text-lg text-slate-600 mb-8">
                            Advanced AI-powered analysis to predict obesity risk and generate personalized wellness plans combining medical science and lifestyle data.
                        </p>
                    </div>
                )}


                <section className={`transition-all duration-500 ${predictionData ? 'hidden' : 'block'}`}>
                    <div className="bg-white rounded-2xl shadow-xl border border-slate-100 overflow-hidden">
                        <InputForm onResult={setPredictionData} />
                    </div>
                </section>


                {predictionData && !planData && (
                    <section className="animate-fade-in space-y-8">
                        <div className="flex justify-between items-center">
                            <h2 className="text-2xl font-bold">Analysis Results</h2>
                            <button
                                onClick={() => setPredictionData(null)}
                                className="text-sm text-slate-500 hover:text-slate-800 underline"
                            >
                                Start Over
                            </button>
                        </div>
                        <ResultsDashboard data={predictionData} onPlanGenerated={setPlanData} />
                    </section>
                )}


                {planData && (
                    <section className="animate-fade-in space-y-8">
                        <div className="flex justify-between items-center">
                            <h2 className="text-2xl font-bold">Your Personalized Plan</h2>
                            <div className="flex gap-4">
                                <button
                                    onClick={() => setPlanData(null)}
                                    className="text-sm text-slate-500 hover:text-slate-800 underline"
                                >
                                    Back to Results
                                </button>
                                <button
                                    onClick={() => window.print()}
                                    className="bg-slate-800 text-white px-4 py-2 rounded-lg text-sm hover:bg-slate-700 transition"
                                >
                                    Print Plan
                                </button>
                            </div>
                        </div>
                        <PersonalizedPlan plan={planData} />
                    </section>
                )}
            </main>

            <footer className="bg-slate-900 text-slate-400 py-12 mt-20">
                <div className="max-w-7xl mx-auto px-4 text-center">
                    <p className="mb-4">© 2026 Obesity Risk Tracker. Academic Project.</p>
                    <p className="text-xs max-w-md mx-auto text-slate-500">
                        Disclaimer: The AI-generated advice is for informational purposes only and does not constitute medical diagnosis or treatment. Always consult with a healthcare professional.
                    </p>
                </div>
            </footer>


            {predictionData && <FeedbackForm assessmentId={predictionData.assessment_id} />}
        </div>
    );
}

export default App;
