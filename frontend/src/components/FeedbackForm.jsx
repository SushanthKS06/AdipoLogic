import React, { useState } from 'react';
import { MessageSquare, Star, Send } from 'lucide-react';
import client from '../api/client';

const FeedbackForm = ({ assessmentId }) => {
    const [isOpen, setIsOpen] = useState(false);
    const [followedPlan, setFollowedPlan] = useState(true);
    const [comments, setComments] = useState('');
    const [submitted, setSubmitted] = useState(false);
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!assessmentId) return;

        setLoading(true);
        try {
            await client.post('/feedback', {
                assessment_id: assessmentId,
                followed_plan: followedPlan,
                comments: comments
            });
            setSubmitted(true);
            setTimeout(() => setIsOpen(false), 2000);
        } catch (err) {
            console.error(err);
            alert("Failed to submit feedback");
        } finally {
            setLoading(false);
        }
    };

    if (!assessmentId) return null;

    return (
        <>

            <button
                onClick={() => setIsOpen(!isOpen)}
                className="fixed bottom-8 right-8 bg-blue-600 text-white p-4 rounded-full shadow-lg hover:bg-blue-700 transition-all z-50 flex items-center gap-2 group"
            >
                <MessageSquare size={24} />
                <span className="max-w-0 overflow-hidden group-hover:max-w-xs transition-all duration-300 whitespace-nowrap">
                    Give Feedback
                </span>
            </button>


            {isOpen && (
                <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4 backdrop-blur-sm animate-in fade-in duration-200">
                    <div className="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6 animate-in zoom-in-95 duration-200">
                        <div className="flex justify-between items-center mb-6">
                            <h3 className="text-xl font-bold text-slate-800">Weekly Follow-up</h3>
                            <button onClick={() => setIsOpen(false)} className="text-slate-400 hover:text-slate-600">
                                ✕
                            </button>
                        </div>

                        {submitted ? (
                            <div className="text-center py-8 text-green-600">
                                <Star size={48} className="mx-auto mb-4" fill="currentColor" />
                                <p className="font-bold text-lg">Thank you for your feedback!</p>
                            </div>
                        ) : (
                            <form onSubmit={handleSubmit} className="space-y-4">
                                <div>
                                    <label className="block text-sm font-medium text-slate-700 mb-2">
                                        Did you follow your last plan?
                                    </label>
                                    <div className="flex gap-4">
                                        <button
                                            type="button"
                                            onClick={() => setFollowedPlan(true)}
                                            className={`flex-1 py-2 rounded-lg border transition ${followedPlan ? 'bg-green-50 border-green-500 text-green-700 font-bold' : 'border-slate-200 text-slate-600 hover:bg-slate-50'}`}
                                        >
                                            Yes, I did
                                        </button>
                                        <button
                                            type="button"
                                            onClick={() => setFollowedPlan(false)}
                                            className={`flex-1 py-2 rounded-lg border transition ${!followedPlan ? 'bg-red-50 border-red-500 text-red-700 font-bold' : 'border-slate-200 text-slate-600 hover:bg-slate-50'}`}
                                        >
                                            No, I couldn't
                                        </button>
                                    </div>
                                </div>

                                <div>
                                    <label className="block text-sm font-medium text-slate-700 mb-2">
                                        Comments / Progress Check
                                    </label>
                                    <textarea
                                        value={comments}
                                        onChange={(e) => setComments(e.target.value)}
                                        className="w-full rounded-lg border-slate-200 border p-3 text-sm focus:ring-2 focus:ring-blue-500 outline-none h-24 resize-none"
                                        placeholder="How are you feeling? Any weight changes?"
                                    ></textarea>
                                </div>

                                <button
                                    type="submit"
                                    disabled={loading}
                                    className="w-full bg-slate-900 text-white py-3 rounded-lg font-bold hover:bg-slate-800 transition flex items-center justify-center gap-2"
                                >
                                    {loading ? 'Submitting...' : (
                                        <>
                                            Match Report <Send size={18} />
                                        </>
                                    )}
                                </button>
                            </form>
                        )}
                    </div>
                </div>
            )}
        </>
    );
};

export default FeedbackForm;
