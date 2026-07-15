<script>
document.addEventListener("DOMContentLoaded", () => {
  const targets = document.querySelectorAll("main h2, main h3, .metric-band, .quarto-figure, .method-strip");
  targets.forEach((node) => node.setAttribute("data-reveal", ""));
  document.documentElement.classList.add("reveal-ready");

  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    targets.forEach((node) => node.classList.add("is-visible"));
    return;
  }

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("is-visible");
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });

  targets.forEach((node) => observer.observe(node));
});
</script>

