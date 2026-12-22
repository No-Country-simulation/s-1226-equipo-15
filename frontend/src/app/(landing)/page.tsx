import {
  CommonErrorsSection,
  CourseScopeSection,
  EssentialToolsForLearningSection,
  FeedbackStrategiesSection,
  FinalCtaSection,
  HeroSection,
  HowItWorksSection,
  KeyConceptsSection,
  WrappingUpSection,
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
      <WrappingUpSection />
      <FinalCtaSection />
    </div>
  );
}
