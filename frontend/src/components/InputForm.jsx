import React, { useState } from 'react';
import { predictRisk } from '../api/client';
import { Loader2, ArrowRight } from 'lucide-react';

const InputForm = ({ onResult }) => {
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [formData, setFormData] = useState({
        age: 25,
        gender: 'Male',
        height: 1.75,

        weight: 70,

        family_history: 'yes',
        favc: 'yes',
        fcvc: 2.0,
        ncp: 3.0,
        caec: 'Sometimes',
        smoke: 'no',
        ch2o: 2.0,
        scc: 'no',
        faf: 1.0,
        tue: 1.0,
        calc: 'Sometimes',
        mtrans: 'Public_Transportation'
    });

    const handleChange = (e) => {
        const { name, value, type } = e.target;
        setFormData(prev => ({
            ...prev,
            [name]: type === 'number' ? parseFloat(value) : value
        }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError(null);
        try {
            const result = await predictRisk(formData);
            onResult(result);
        } catch (err) {
            console.error(err);
            setError("Failed to get prediction. Ensure backend is running.");
        } finally {
            setLoading(false);
        }
    };

    const sectionClass = "bg-white p-6 rounded-xl border border-slate-100 shadow-sm";
    const labelClass = "block text-sm font-medium text-slate-700 mb-2";
    const inputClass = "w-full rounded-lg border-slate-200 border p-2.5 text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition";
    const selectClass = "w-full rounded-lg border-slate-200 border p-2.5 text-sm bg-white focus:ring-2 focus:ring-blue-500 outline-none transition";

    return (
        <div className="p-8">
            <div className="mb-8 border-b pb-4">
                <h2 className="text-2xl font-bold text-slate-800">Your Health Profile</h2>
                <p className="text-slate-500">Please provide accurate details for the best prediction.</p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-8">

                <div className={sectionClass}>
                    <h3 className="text-lg font-semibold text-slate-800 mb-4 flex items-center gap-2">
                        <span className="w-8 h-8 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center text-sm">1</span>
                        Basic Information
                    </h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div>
                            <label className={labelClass}>Age</label>
                            <input type="number" name="age" value={formData.age} onChange={handleChange} className={inputClass} required min="10" max="100" />
                        </div>
                        <div>
                            <label className={labelClass}>Gender</label>
                            <select name="gender" value={formData.gender} onChange={handleChange} className={selectClass}>
                                <option value="Male">Male</option>
                                <option value="Female">Female</option>
                            </select>
                        </div>
                        <div>
                            <label className={labelClass}>Height (m)</label>
                            <input type="number" step="0.01" name="height" value={formData.height} onChange={handleChange} className={inputClass} required min="0.5" max="2.5" />
                        </div>
                        <div>
                            <label className={labelClass}>Weight (kg)</label>
                            <input type="number" step="0.1" name="weight" value={formData.weight} onChange={handleChange} className={inputClass} required min="20" max="300" />
                        </div>
                        <div>
                            <label className={labelClass}>Family History of Overweight</label>
                            <select name="family_history" value={formData.family_history} onChange={handleChange} className={selectClass}>
                                <option value="yes">Yes</option>
                                <option value="no">No</option>
                            </select>
                        </div>
                    </div>
                </div>


                <div className={sectionClass}>
                    <h3 className="text-lg font-semibold text-slate-800 mb-4 flex items-center gap-2">
                        <span className="w-8 h-8 rounded-full bg-indigo-100 text-indigo-600 flex items-center justify-center text-sm">2</span>
                        Eating Habits
                    </h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div>
                            <label className={labelClass}>Frequent Consumption of High Calorie Food (FAVC)</label>
                            <select name="favc" value={formData.favc} onChange={handleChange} className={selectClass}>
                                <option value="yes">Yes</option>
                                <option value="no">No</option>
                            </select>
                        </div>
                        <div>
                            <label className={labelClass}>Freq. of Vegetable Consumption (FCVC) (1-3)</label>
                            <input type="number" step="0.1" name="fcvc" value={formData.fcvc} onChange={handleChange} className={inputClass} min="1" max="3" />
                        </div>
                        <div>
                            <label className={labelClass}>Number of Main Meals (NCP) (1-4)</label>
                            <input type="number" step="0.1" name="ncp" value={formData.ncp} onChange={handleChange} className={inputClass} min="1" max="4" />
                        </div>
                        <div>
                            <label className={labelClass}>Consumption of Food Betw. Meals (CAEC)</label>
                            <select name="caec" value={formData.caec} onChange={handleChange} className={selectClass}>
                                <option value="no">No</option>
                                <option value="Sometimes">Sometimes</option>
                                <option value="Frequently">Frequently</option>
                                <option value="Always">Always</option>
                            </select>
                        </div>
                        <div>
                            <label className={labelClass}>Daily Water Intake (CH2O) (1-3 Liters)</label>
                            <input type="number" step="0.1" name="ch2o" value={formData.ch2o} onChange={handleChange} className={inputClass} min="1" max="3" />
                        </div>
                        <div>
                            <label className={labelClass}>Alcohol Consumption (CALC)</label>
                            <select name="calc" value={formData.calc} onChange={handleChange} className={selectClass}>
                                <option value="no">No</option>
                                <option value="Sometimes">Sometimes</option>
                                <option value="Frequently">Frequently</option>
                                <option value="Always">Always</option>
                            </select>
                        </div>
                        <div>
                            <label className={labelClass}>Calorie Consumption Monitoring (SCC)</label>
                            <select name="scc" value={formData.scc} onChange={handleChange} className={selectClass}>
                                <option value="yes">Yes</option>
                                <option value="no">No</option>
                            </select>
                        </div>
                    </div>
                </div>


                <div className={sectionClass}>
                    <h3 className="text-lg font-semibold text-slate-800 mb-4 flex items-center gap-2">
                        <span className="w-8 h-8 rounded-full bg-rose-100 text-rose-600 flex items-center justify-center text-sm">3</span>
                        Lifestyle & Activity
                    </h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div>
                            <label className={labelClass}>Smoking</label>
                            <select name="smoke" value={formData.smoke} onChange={handleChange} className={selectClass}>
                                <option value="yes">Yes</option>
                                <option value="no">No</option>
                            </select>
                        </div>
                        <div>
                            <label className={labelClass}>Physical Activity Frequency (FAF) (0-3)</label>
                            <input type="number" step="0.1" name="faf" value={formData.faf} onChange={handleChange} className={inputClass} min="0" max="3" />
                        </div>
                        <div>
                            <label className={labelClass}>Time Using Technology (TUE) (0-2)</label>
                            <input type="number" step="0.1" name="tue" value={formData.tue} onChange={handleChange} className={inputClass} min="0" max="2" />
                        </div>
                        <div>
                            <label className={labelClass}>Transportation Used (MTRANS)</label>
                            <select name="mtrans" value={formData.mtrans} onChange={handleChange} className={selectClass}>
                                <option value="Public_Transportation">Public Transportation</option>
                                <option value="Automobile">Automobile</option>
                                <option value="Motorbike">Motorbike</option>
                                <option value="Bike">Bike</option>
                                <option value="Walking">Walking</option>
                            </select>
                        </div>
                    </div>
                </div>

                {error && (
                    <div className="p-4 bg-red-50 text-red-700 rounded-lg text-sm border border-red-200">
                        {error}
                    </div>
                )}

                <div className="pt-4 flex justify-end">
                    <button
                        type="submit"
                        disabled={loading}
                        className="group relative inline-flex items-center justify-center px-8 py-3 text-base font-medium text-white bg-blue-600 rounded-full hover:bg-blue-700 transition-all shadow-lg hover:shadow-xl focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-70 disabled:cursor-not-allowed"
                    >
                        {loading ? (
                            <>
                                <Loader2 className="animate-spin mr-2" size={20} />
                                Analyzing Profile...
                            </>
                        ) : (
                            <>
                                Analyze Risk
                                <ArrowRight className="ml-2 group-hover:translate-x-1 transition-transform" size={20} />
                            </>
                        )}
                    </button>
                </div>
            </form>
        </div>
    );
};

export default InputForm;
