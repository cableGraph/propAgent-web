import { motion } from 'motion/react';
import {
    MessageSquare,
    Calendar,
    FileText,
    Star,
    Clock,
    PhoneCall,
    TrendingUp,
    Globe,
    MessageCircle,
    Database,
    ShieldAlert,
    ArrowRight,
    CheckCircle2
} from 'lucide-react';

function Navbar() {
    return (
        <nav className="fixed top-0 left-0 right-0 bg-white/80 backdrop-blur-md z-50 border-b border-stone-100">
            <div className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
                <div className="font-bold text-2xl tracking-tight text-stone-900 flex items-center gap-2">
                    <div className="w-8 h-8 bg-rust-600 rounded-lg flex items-center justify-center text-white">
                        <span className="font-serif italic">P</span>
                    </div>
                    PropAgent <span className="text-rust-600">Systems</span>
                </div>
                <div className="hidden md:flex items-center gap-8 text-sm font-medium text-stone-600">
                    <a href="#features" className="hover:text-rust-600 transition-colors">Features</a>
                    <a href="#how-it-works" className="hover:text-rust-600 transition-colors">How it Works</a>
                    <a href="#roi" className="hover:text-rust-600 transition-colors">ROI</a>
                </div>
                <button className="bg-stone-900 hover:bg-stone-800 text-white px-5 py-2.5 rounded-lg text-sm font-medium transition-colors">
                    Book Demo
                </button>
            </div>
        </nav>
    );
}

function Hero() {
    return (
        <section className="pt-32 pb-20 px-6 max-w-7xl mx-auto grid lg:grid-cols-2 gap-12 items-center">
            <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6 }}
            >
                <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-rust-50 border border-rust-100 text-rust-800 text-sm font-medium mb-6">
                    <span className="w-2 h-2 rounded-full bg-rust-600 animate-pulse" />
                    Slow response = lost deals
                </div>
                <h1 className="text-5xl lg:text-7xl font-bold tracking-tight leading-[1.1] mb-6 text-stone-900">
                    Never Miss a <br />
                    <span className="text-rust-600">Lead Again</span>
                </h1>
                <p className="text-xl text-stone-600 mb-8 max-w-lg leading-relaxed">
                    AI Agents for Realtors. We help real estate professionals automate follow-ups, qualify leads, and book showings 24/7.
                </p>
                <div className="flex flex-col sm:flex-row gap-4">
                    <button className="bg-rust-600 hover:bg-rust-700 text-white px-8 py-4 rounded-xl font-medium text-lg transition-colors flex items-center justify-center gap-2 shadow-lg shadow-rust-600/20">
                        Schedule a Consultation
                        <ArrowRight className="w-5 h-5" />
                    </button>
                    <button className="bg-white border border-stone-200 hover:border-rust-200 hover:bg-rust-50 text-stone-800 px-8 py-4 rounded-xl font-medium text-lg transition-colors">
                        See How it Works
                    </button>
                </div>
            </motion.div>

            <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.6, delay: 0.2 }}
                className="relative"
            >
                {/* Abstract/Mock Chat UI */}
                <div className="bg-white rounded-3xl shadow-2xl border border-stone-100 p-6 relative z-10">
                    <div className="flex items-center gap-4 mb-6 pb-6 border-b border-stone-100">
                        <div className="w-12 h-12 rounded-xl bg-rust-50 flex items-center justify-center text-rust-600 font-bold text-xl">
                            <span className="font-serif italic">P</span>
                        </div>
                        <div>
                            <h3 className="font-bold text-stone-900">PropAgent AI</h3>
                            <p className="text-sm text-emerald-600 flex items-center gap-1.5 font-medium">
                                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" /> Online
                            </p>
                        </div>
                    </div>

                    <div className="space-y-5">
                        <div className="flex gap-3">
                            <div className="w-8 h-8 rounded-full bg-stone-100 flex-shrink-0" />
                            <div className="bg-stone-50 border border-stone-100 rounded-2xl rounded-tl-none p-4 text-stone-800 max-w-[85%] text-sm leading-relaxed">
                                Hi, I'm interested in the property at 123 Main St. Is it still available?
                            </div>
                        </div>
                        <div className="flex gap-3 flex-row-reverse">
                            <div className="w-8 h-8 rounded-full bg-rust-600 flex-shrink-0 flex items-center justify-center text-white text-xs font-bold">AI</div>
                            <div className="bg-rust-600 text-white rounded-2xl rounded-tr-none p-4 max-w-[85%] text-sm leading-relaxed shadow-md shadow-rust-600/10">
                                Hello! Yes, 123 Main St is still available. I'd be happy to help you schedule a viewing. Are you pre-approved for a mortgage?
                            </div>
                        </div>
                        <div className="flex gap-3">
                            <div className="w-8 h-8 rounded-full bg-stone-100 flex-shrink-0" />
                            <div className="bg-stone-50 border border-stone-100 rounded-2xl rounded-tl-none p-4 text-stone-800 max-w-[85%] text-sm leading-relaxed">
                                Yes, I am. I'd love to see it this Thursday.
                            </div>
                        </div>
                        <div className="flex gap-3 flex-row-reverse">
                            <div className="w-8 h-8 rounded-full bg-rust-600 flex-shrink-0 flex items-center justify-center text-white text-xs font-bold">AI</div>
                            <div className="bg-rust-600 text-white rounded-2xl rounded-tr-none p-4 max-w-[85%] text-sm leading-relaxed shadow-md shadow-rust-600/10">
                                Great! I have Thursday at 2:00 PM or 4:30 PM available. Which works better for you?
                            </div>
                        </div>
                    </div>
                </div>

                {/* Decorative elements */}
                <div className="absolute -top-10 -right-10 w-40 h-40 bg-rust-200 rounded-full mix-blend-multiply filter blur-3xl opacity-50" />
                <div className="absolute -bottom-10 -left-10 w-40 h-40 bg-amber-200 rounded-full mix-blend-multiply filter blur-3xl opacity-50" />
            </motion.div>
        </section>
    );
}

function ROIMath() {
    const stats = [
        { value: "3x", label: "Faster Response Time", icon: Clock },
        { value: "0%", label: "Missed Calls", icon: PhoneCall },
        { value: "42%", label: "More Booked Appointments", icon: TrendingUp },
    ];

    return (
        <section id="roi" className="py-20 bg-stone-950 text-white">
            <div className="max-w-7xl mx-auto px-6">
                <div className="grid md:grid-cols-3 gap-12 md:gap-8 divide-y md:divide-y-0 md:divide-x divide-stone-800">
                    {stats.map((stat, i) => (
                        <div key={i} className="pt-8 md:pt-0 md:px-8 first:pl-0 last:pr-0 flex flex-col items-center text-center">
                            <stat.icon className="w-8 h-8 text-rust-400 mb-5" />
                            <div className="text-5xl lg:text-6xl font-bold mb-3 tracking-tight">{stat.value}</div>
                            <div className="text-stone-400 font-medium text-lg">{stat.label}</div>
                        </div>
                    ))}
                </div>
            </div>
        </section>
    );
}

function InteractiveDemo() {
    const steps = [
        { title: "New Lead Arrives", desc: "From Zillow, Website, or Social Media" },
        { title: "Instant Reply", desc: "Agent replies via Voice or WhatsApp in < 1 min" },
        { title: "Qualification", desc: "Checks budget, location, and financing status" },
        { title: "Follow-up Sequence", desc: "Runs multi-touch nurture if not ready" },
        { title: "Appointment Booked", desc: "Syncs directly to your calendar" },
    ];

    return (
        <section id="how-it-works" className="py-32 px-6 max-w-5xl mx-auto">
            <div className="text-center mb-20">
                <h2 className="text-4xl md:text-5xl font-bold mb-6 text-stone-900 tracking-tight">How It Works</h2>
                <p className="text-stone-600 text-xl max-w-2xl mx-auto">The autonomous pipeline from lead to showing.</p>
            </div>

            <div className="relative">
                {/* Vertical Line */}
                <div className="absolute left-[27px] md:left-1/2 top-0 bottom-0 w-0.5 bg-rust-100 md:-translate-x-1/2" />

                <div className="space-y-16">
                    {steps.map((step, i) => (
                        <motion.div
                            key={i}
                            initial={{ opacity: 0, y: 20 }}
                            whileInView={{ opacity: 1, y: 0 }}
                            viewport={{ once: true, margin: "-100px" }}
                            transition={{ delay: i * 0.1 }}
                            className={`relative flex flex-col md:flex-row items-start md:items-center gap-8 md:gap-16 ${i % 2 === 0 ? 'md:flex-row-reverse' : ''}`}
                        >
                            {/* Timeline Dot */}
                            <div className="absolute left-0 md:left-1/2 w-14 h-14 bg-white border-4 border-rust-50 rounded-full flex items-center justify-center md:-translate-x-1/2 z-10 shadow-sm">
                                <div className="w-3.5 h-3.5 bg-rust-600 rounded-full" />
                            </div>

                            <div className={`pl-20 md:pl-0 w-full md:w-1/2 ${i % 2 === 0 ? 'md:text-left' : 'md:text-right'}`}>
                                <div className="bg-white p-8 rounded-3xl shadow-sm border border-stone-100 hover:border-rust-200 transition-colors group">
                                    <div className="text-rust-600 font-bold text-sm mb-2 tracking-wider uppercase">Step 0{i + 1}</div>
                                    <h3 className="text-2xl font-bold mb-3 text-stone-900 group-hover:text-rust-700 transition-colors">{step.title}</h3>
                                    <p className="text-stone-600 text-lg">{step.desc}</p>
                                </div>
                            </div>
                        </motion.div>
                    ))}
                </div>
            </div>
        </section>
    );
}

function FeatureGrid() {
    const features = [
        {
            icon: MessageSquare,
            title: "Lead Response Agent",
            desc: "Instant reply to inquiries, lead qualification, and booking showings."
        },
        {
            icon: Clock,
            title: "Follow-Up Agent",
            desc: "Automated nurture messages and multi-touch follow-ups to keep the pipeline warm."
        },
        {
            icon: Calendar,
            title: "Appointment Booking Agent",
            desc: "Syncs calendars, schedules property viewings, and sends reminders."
        },
        {
            icon: FileText,
            title: "Document Collection Agent",
            desc: "Gathers buyer/seller docs and tracks missing items seamlessly."
        },
        {
            icon: Star,
            title: "Review & Referral Agent",
            desc: "Post-closing follow-up and review request automation."
        }
    ];

    return (
        <section id="features" className="py-32 bg-stone-50 border-y border-stone-100">
            <div className="max-w-7xl mx-auto px-6">
                <div className="mb-20 md:w-2/3">
                    <h2 className="text-4xl md:text-5xl font-bold mb-6 text-stone-900 tracking-tight">The Core Agent Product Stack</h2>
                    <p className="text-xl text-stone-600 leading-relaxed">Everything you need to automate your real estate business, built into one seamless platform.</p>
                </div>

                <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
                    {features.map((feature, i) => (
                        <div key={i} className="bg-white p-10 rounded-[2rem] border border-stone-100 shadow-sm hover:shadow-xl hover:-translate-y-1 transition-all duration-300">
                            <div className="w-14 h-14 bg-rust-50 rounded-2xl flex items-center justify-center text-rust-600 mb-8">
                                <feature.icon className="w-7 h-7" />
                            </div>
                            <h3 className="text-2xl font-bold mb-4 text-stone-900">{feature.title}</h3>
                            <p className="text-stone-600 leading-relaxed text-lg">{feature.desc}</p>
                        </div>
                    ))}
                </div>
            </div>
        </section>
    );
}

function TechnicalCapabilities() {
    const capabilities = [
        { icon: Globe, title: "Multilingual Support", desc: "Communicate fluently with clients in their preferred language." },
        { icon: MessageCircle, title: "Omnichannel Integration", desc: "Seamlessly handles WhatsApp and natural human-like Voice calls." },
        { icon: Database, title: "Backend Sync", desc: "Deep CRM integration with 24/7 cloud uptime." },
        { icon: ShieldAlert, title: "Objection Handling", desc: "Smartly navigates 'Just browsing' or 'I'll call back later'." },
    ];

    return (
        <section className="py-32 px-6 max-w-7xl mx-auto">
            <div className="grid lg:grid-cols-2 gap-20 items-center">
                <div>
                    <h2 className="text-4xl md:text-5xl font-bold mb-8 text-stone-900 tracking-tight">Human Synthesis Technology</h2>
                    <p className="text-xl text-stone-600 mb-12 leading-relaxed">
                        Our AI doesn't sound like a robot. It's designed to feel 100% human, providing reliable, outcome-oriented conversations that build trust and close deals.
                    </p>
                    <div className="space-y-8">
                        {capabilities.map((cap, i) => (
                            <div key={i} className="flex gap-5">
                                <div className="mt-1 w-8 h-8 rounded-full bg-rust-50 flex items-center justify-center flex-shrink-0">
                                    <CheckCircle2 className="w-5 h-5 text-rust-600" />
                                </div>
                                <div>
                                    <h4 className="text-xl font-bold text-stone-900 mb-2">{cap.title}</h4>
                                    <p className="text-stone-600 text-lg">{cap.desc}</p>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
                <div className="bg-stone-950 rounded-[2.5rem] p-10 text-stone-300 font-mono text-sm overflow-hidden relative shadow-2xl border border-stone-800">
                    <div className="absolute top-0 left-0 right-0 h-14 bg-stone-900 flex items-center px-6 gap-2 border-b border-stone-800">
                        <div className="w-3.5 h-3.5 rounded-full bg-red-500/80" />
                        <div className="w-3.5 h-3.5 rounded-full bg-yellow-500/80" />
                        <div className="w-3.5 h-3.5 rounded-full bg-green-500/80" />
                    </div>
                    <div className="pt-10 space-y-5 opacity-90 text-base">
                        <p><span className="text-rust-400 font-bold">System</span>: Initializing PropAgent Core...</p>
                        <p><span className="text-rust-400 font-bold">System</span>: Connecting to CRM Database [OK]</p>
                        <p><span className="text-rust-400 font-bold">System</span>: Voice Synthesis Engine [ONLINE]</p>
                        <p className="text-stone-500">----------------------------------------</p>
                        <p><span className="text-emerald-400 font-bold">Event</span>: Inbound Lead Detected (Source: Zillow)</p>
                        <p><span className="text-amber-400 font-bold">Action</span>: Analyzing intent & language...</p>
                        <p><span className="text-amber-400 font-bold">Action</span>: Generating localized response (es-MX)...</p>
                        <p><span className="text-emerald-400 font-bold">Status</span>: Message sent via WhatsApp (0.8s latency)</p>
                        <p className="animate-pulse text-rust-400 font-bold text-xl">_</p>
                    </div>
                </div>
            </div>
        </section>
    );
}

function CTA() {
    return (
        <section className="py-32 bg-rust-700 text-white text-center px-6 relative overflow-hidden">
            {/* Background pattern */}
            <div className="absolute inset-0 opacity-10" style={{ backgroundImage: 'radial-gradient(#fff 1px, transparent 1px)', backgroundSize: '32px 32px' }} />

            <div className="max-w-4xl mx-auto relative z-10">
                <h2 className="text-5xl md:text-6xl font-bold mb-8 tracking-tight">Ready to scale your real estate business?</h2>
                <p className="text-2xl text-rust-100 mb-12 max-w-2xl mx-auto leading-relaxed">
                    Stop losing deals to slow response times. Let our AI agents handle the busywork so you can focus on closing.
                </p>
                <button className="bg-white text-rust-900 px-10 py-5 rounded-2xl font-bold text-xl hover:bg-rust-50 transition-all hover:scale-105 shadow-2xl shadow-black/20">
                    Schedule Your Consultation
                </button>
            </div>
        </section>
    );
}

function Footer() {
    return (
        <footer className="bg-stone-950 text-stone-400 py-16 px-6 text-center md:text-left text-sm border-t border-stone-900">
            <div className="max-w-7xl mx-auto flex flex-col md:flex-row justify-between items-center gap-8">
                <div className="flex items-center gap-3 font-bold text-white text-xl">
                    <div className="w-8 h-8 bg-rust-600 rounded-lg flex items-center justify-center">
                        <span className="font-serif italic text-sm">P</span>
                    </div>
                    PropAgent Systems
                </div>
                <p className="text-base">© {new Date().getFullYear()} PropAgent Systems. All rights reserved.</p>
                <div className="flex gap-8 text-base font-medium">
                    <a href="#" className="hover:text-white transition-colors">Privacy Policy</a>
                    <a href="#" className="hover:text-white transition-colors">Terms of Service</a>
                </div>
            </div>
        </footer>
    );
}

export default function App() {
    return (
        <div className="min-h-screen flex flex-col selection:bg-rust-200 selection:text-rust-900">
            <Navbar />
            <main className="flex-grow pt-20">
                <Hero />
                <ROIMath />
                <InteractiveDemo />
                <FeatureGrid />
                <TechnicalCapabilities />
                <CTA />
            </main>
            <Footer />
        </div>
    );
}
