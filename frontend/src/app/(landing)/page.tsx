import {
  CommonErrorsSection,
  CourseScopeSection,
  EssentialToolsForLearningSection,
  FaqSection,
  FeedbackStrategiesSection,
  FinalCtaSection,
  HeroSection,
  HowItWorksSection,
  KeyConceptsSection,
} from "./_components/sections";

export default function LandingPage() {
  return (
    <div>
      <HeroSection />
      <KeyConceptsSection />
      <HowItWorksSection />
      <CommonErrorsSection />
      <EssentialToolsForLearningSection />
      <CourseScopeSection />
      <FeedbackStrategiesSection />
      <FaqSection />
      <FinalCtaSection />
    </div>
  );
}
