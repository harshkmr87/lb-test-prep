import { Link } from 'react-router-dom'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { CheckCircle, Users, Clock, MessageSquare, DollarSign, Zap, Target, Quote } from 'lucide-react'

export function LandingPage() {
  return (
    <div className="min-h-screen bg-white">
      {/* Navigation */}
      <nav className="border-b bg-white/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <img src="/avologo.svg" alt="AvoCase Prep Logo" className="w-8 h-8" />
              <span className="text-2xl font-bold text-slate-800">AvoCase Prep</span>
            </div>
            <div className="hidden md:flex items-center space-x-8">
              <a href="#features" className="text-slate-600 hover:text-slate-900">Features</a>
              <a href="#challenges" className="text-slate-600 hover:text-slate-900">Challenges</a>
              <a href="#solution" className="text-slate-600 hover:text-slate-900">Solution</a>
              <a href="#steps" className="text-slate-600 hover:text-slate-900">Get Started</a>
            </div>
            <Button asChild>
              <Link to="/cases">Start Free Practice</Link>
            </Button>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="py-20 bg-gradient-to-br from-green-50 via-white to-blue-50">
        <div className="container mx-auto px-4 text-center">
          <div className="max-w-4xl mx-auto">
            <h1 className="text-6xl md:text-7xl font-bold text-slate-900 mb-6 leading-tight">
              AI-Powered Case Interview Prep
            </h1>
            <p className="text-xl md:text-2xl text-slate-600 mb-8 leading-relaxed">
              Master the consulting case interview in the AI era. Get expert-level feedback, 
              unlimited practice, and personalized coaching anytime, anywhere.
            </p>
            <p className="text-lg text-slate-500 mb-12">
              It's that simple.
            </p>
            <Button asChild size="lg" className="text-lg px-8 py-4 h-auto bg-gradient-to-r from-green-600 to-blue-600 hover:from-green-700 hover:to-blue-700">
              <Link to="/cases">Start Free Practice</Link>
            </Button>
          </div>
        </div>
      </section>
      
      {/* Social Proof */}
      <section className="py-16 bg-slate-50">
        <div className="container mx-auto px-4 text-center">
          <h2 className="text-3xl font-bold text-slate-800 mb-4">
            Don't Just Take Our Words For It
          </h2>
          <p className="text-lg text-slate-600 mb-12">
            We've already helped many to achieve their consulting dream offers
          </p>
          <div className="grid md:grid-cols-3 gap-8 max-w-4xl mx-auto">
            {[
              {
                quote: "AvoCase Prep transformed my case interview skills. The AI feedback was incredibly detailed and helped me land my dream job at McKinsey.",
                author: "Sarah Chen",
                role: "McKinsey & Company"
              },
              {
                quote: "The voice practice feature was a game-changer. I could practice anywhere, anytime, and the feedback was spot-on.",
                author: "Michael Rodriguez",
                role: "BCG"
              },
              {
                quote: "Finally, a platform that understands what consultants actually need. The case library is comprehensive and the AI is incredibly smart.",
                author: "Emily Watson",
                role: "Bain & Company"
              }
            ].map((testimonial, index) => (
              <Card key={index} className="text-left">
                <CardContent className="pt-6">
                  <Quote className="w-8 h-8 text-green-500 mb-4" />
                  <p className="text-slate-600 mb-4 italic">"{testimonial.quote}"</p>
                  <div>
                    <p className="font-semibold text-slate-800">{testimonial.author}</p>
                    <p className="text-sm text-slate-500">{testimonial.role}</p>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Challenges Section */}
      <section id="challenges" className="py-20 bg-white">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-slate-800 mb-4">
              We Know the Challenges —<br />
              We've Been There Too
            </h2>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
            {[
              {
                icon: <Users className="w-8 h-8 text-red-500" />,
                title: "Finding the Right Case Partner",
                description: "Struggling to connect with the right peers for consistent practice sessions, especially when you are just starting out."
              },
              {
                icon: <Clock className="w-8 h-8 text-orange-500" />,
                title: "Fighting Time Constraints",
                description: "Finding time to schedule practice sessions around your busy academic or professional life can be tough, especially when you have to give a case to practice a case."
              },
              {
                icon: <MessageSquare className="w-8 h-8 text-yellow-500" />,
                title: "Navigating Inconsistent Feedback",
                description: "Getting different advice from every practice partner makes it hard to know what to trust—and even harder to improve with confidence."
              },
              {
                icon: <DollarSign className="w-8 h-8 text-purple-500" />,
                title: "Affording Quality Coaching",
                description: "Let's be real—working with a case coach can cost thousands over one recruiting cycle. Not everyone has that kind of budget, and it shouldn't be the reason you feel behind."
              }
            ].map((challenge, index) => (
              <Card key={index} className="h-full">
                <CardHeader>
                  <div className="flex items-center space-x-3 mb-2">
                    {challenge.icon}
                    <CardTitle className="text-lg">{challenge.title}</CardTitle>
                  </div>
                </CardHeader>
                <CardContent>
                  <p className="text-slate-600">{challenge.description}</p>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Solution Section */}
      <section id="solution" className="py-20 bg-gradient-to-br from-green-50 to-blue-50">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-slate-800 mb-4">
              So We Built the Tool We Wish We Had
            </h2>
            <p className="text-xl text-slate-600 mb-4">
              Democratizing Access to Top-Tier Consulting Case Interview Training
            </p>
            <p className="text-lg text-slate-500 italic">
              — Built by Consultants, for Future Consultants
            </p>
          </div>
          <div className="grid md:grid-cols-3 gap-8 max-w-5xl mx-auto">
            {[
              {
                icon: <Target className="w-12 h-12 text-green-600" />,
                title: "Level Playing Field",
                description: "AvoCase Prep platform ensures every candidate, regardless of background or connections, can access the same high-quality consulting case interview preparation"
              },
              {
                icon: <DollarSign className="w-12 h-12 text-blue-600" />,
                title: "Budget Friendly",
                description: "We've eliminated the financial barriers to excellent case interview prep, making elite consulting careers accessible to talented individuals from all backgrounds"
              },
              {
                icon: <Zap className="w-12 h-12 text-purple-600" />,
                title: "On-Demand Access",
                description: "Practice whenever works for you – early mornings, late nights, between classes or meetings – without scheduling headaches or time zone complications"
              }
            ].map((benefit, index) => (
              <Card key={index} className="text-center h-full">
                <CardHeader>
                  <div className="mx-auto mb-4 p-4 bg-white rounded-full w-fit shadow-lg">
                    {benefit.icon}
                  </div>
                  <CardTitle className="text-xl">{benefit.title}</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-slate-600">{benefit.description}</p>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Getting Started Steps */}
      <section id="steps" className="py-20 bg-white">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-slate-800 mb-4">
              Getting Started in 3 Steps
            </h2>
          </div>
          <div className="max-w-4xl mx-auto">
            <div className="space-y-12">
              {[
                {
                  step: "1",
                  title: "Try Free Case",
                  description: "Experience our platform with a complimentary case interview simulation. No credit card required to get started.",
                  icon: <CheckCircle className="w-8 h-8 text-green-600" />
                },
                {
                  step: "2",
                  title: "Practice & Improve",
                  description: "Work through our library of cases at your own pace with either our progressive mode or interview practice mode, receiving detailed feedback and performance analytics after each practice session.",
                  icon: <Target className="w-8 h-8 text-blue-600" />
                },
                {
                  step: "3",
                  title: "Master Case Interview Skills",
                  description: "Refine your case interview approach based on our AI insights until you can consistently demonstrate the skills top consulting firms demand.",
                  icon: <Zap className="w-8 h-8 text-purple-600" />
                }
              ].map((step, index) => (
                <div key={index} className="flex items-start space-x-6">
                  <div className="flex-shrink-0">
                    <div className="w-16 h-16 bg-gradient-to-r from-green-500 to-blue-500 rounded-full flex items-center justify-center text-white text-2xl font-bold">
                      {step.step}
                    </div>
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center space-x-3 mb-3">
                      {step.icon}
                      <h3 className="text-2xl font-bold text-slate-800">{step.title}</h3>
                    </div>
                    <p className="text-lg text-slate-600">{step.description}</p>
                  </div>
                </div>
              ))}
            </div>
            <div className="text-center mt-12">
              <Button asChild size="lg" className="text-lg px-8 py-4 h-auto bg-gradient-to-r from-green-600 to-blue-600 hover:from-green-700 hover:to-blue-700">
                <Link to="/cases">Start Free Practice</Link>
              </Button>
            </div>
          </div>
        </div>
      </section>

      {/* Footer CTA */}
      <section className="py-16 bg-slate-900 text-white">
        <div className="container mx-auto px-4 text-center">
          <div className="flex items-center justify-center space-x-3 mb-6">
            <img src="/avologo.svg" alt="AvoCase Prep Logo" className="w-12 h-12" />
            <span className="text-3xl font-bold">AvoCase Prep</span>
          </div>
          <p className="text-xl text-slate-300 mb-8 max-w-2xl mx-auto">
            Ready to master your case interviews? Join thousands of successful candidates who've landed their dream consulting offers.
          </p>
          <Button asChild size="lg" className="text-lg px-8 py-4 h-auto bg-white text-slate-900 hover:bg-slate-100">
            <Link to="/cases">Start Your Journey Today</Link>
          </Button>
        </div>
      </section>
    </div>
  )
}
