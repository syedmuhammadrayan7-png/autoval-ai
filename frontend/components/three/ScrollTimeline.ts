/** One synchronous update for each ScrollTrigger sample. */
export class ScrollTimeline extends EventTarget {
  value = 0
  sample(value: number) {
    this.value = value
    this.dispatchEvent(new Event('sample'))
  }
}
