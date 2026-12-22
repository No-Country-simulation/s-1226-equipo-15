export function HeroSection() {
  return (
    <section aria-labelledby="section-hero" className="border-b border-border py-12 px-6">
      <h1 id="section-hero" className="font-heading text-2xl font-semibold text-foreground">
        1. Recharge moment
      </h1>
    </section>
  );
}

export { KeyConceptsSection } from "./key-concepts-section";

export function ApplyingKnowledgeSection() {
  return (
    <section aria-labelledby="section-how-it-works" className="border-b border-border py-12 px-6">
      <h2 id="section-how-it-works" className="font-heading text-xl font-semibold text-foreground">
        3.  Applying Knowledge in Real-World Situations
      </h2>
    </section>
  );
}

export { CommonErrorsSection } from "./common-errors-section";

export { EssentialToolsForLearningSection } from "./essential-tools-for-learning-section";

export function CheckSection() {
  return (
    <section aria-labelledby="section-course-scope" className="border-b border-border py-12 px-6">
      <h2 id="section-course-scope" className="font-heading text-xl font-semibold text-foreground">
        6. Check What You’ve Learned
      </h2>
    </section>
  );
}

export { FeedbackStrategiesSection } from "./feedback-strategies-section";

export { WrappingUpSection } from "./wrapping-up-section";

export { InvoiceAndPaymentSection } from "./invoice-and-payment-section";
