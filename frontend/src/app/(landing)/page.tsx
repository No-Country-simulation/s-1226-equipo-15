import {
  CourseScopeSection,
  DemoPreviewSection,
  FaqSection,
  FinalCtaSection,
  HeroSection,
  HowItWorksSection,
  ProblemSection,
  StudentBenefitsSection,
  TeacherBenefitsSection,
} from "./_components/sections";

export default function LandingPage() {
  return (
    <div>
      <HeroSection />
      <ProblemSection />
      <HowItWorksSection />
      <StudentBenefitsSection />
      <TeacherBenefitsSection />
      <CourseScopeSection />
      <DemoPreviewSection />
      <FaqSection />
      <FinalCtaSection />
    </div>
  );
}
