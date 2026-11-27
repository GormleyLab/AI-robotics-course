// The site's guides. Each is a folder of Markdown in the repo: an overview file and one file per
// chapter, each rendered as one page. Add a guide here, with its pages in src/pages/<route>/.
//
// A chapter is { slug, file, number, title, blurb }, plus `steps` if its steps are numbered.
// The assembly guide's chapters stay in chapters.mjs, because the TA review reads them there.
import { chapters as assemblyChapters } from "./chapters.mjs";

export const guides = {
  assembly: {
    route: "assembly",
    dir: "CAD/docs",
    overview: "assembly-guide.md",
    nav: "Assembly guide",
    description: "Illustrated guide to building the robotic arm from parts.",
    review: true, // TA review forms and the review bar
    chapters: assemblyChapters,
  },
  electronics: {
    route: "electronics",
    dir: "docs/electronics",
    overview: "electronics-guide.md",
    nav: "Electronics guide",
    title: "Electronics and programming guide",
    intro: "How the arm's motors work, how to wire them to the Arduino Uno Q, and how to program them.",
    description: "Guide to the arm's motors, wiring and programming on the Arduino Uno Q.",
    status: "Draft", // shown above each page's heading; remove when the guide is final
    review: false,
    chapters: [
      {
        slug: "stepper-motors",
        file: "electronics-1-steppers.md",
        number: 1,
        title: "Stepper motors and the A4988 driver",
        blurb: "How a stepper turns one step at a time, and how the A4988 driver makes it do so from two signals.",
      },
      {
        slug: "servo-motors",
        file: "electronics-2-servos.md",
        number: 2,
        title: "Servo motors and PWM",
        blurb: "How the width of a repeated pulse sets a servo's angle, and what else PWM is used for.",
      },
      {
        slug: "uno-q",
        file: "electronics-3-uno-q.md",
        number: 3,
        title: "The Arduino Uno Q",
        blurb: "The board's two processors, its pins and voltage limits, and how to power it.",
      },
      {
        slug: "wiring",
        file: "electronics-4-wiring.md",
        number: 4,
        title: "Wiring the arm",
        blurb: "The CNC shield, the four stepper drivers, the limit switches, the servo and the 12 V supply.",
      },
      {
        slug: "app-lab",
        file: "electronics-5-app-lab.md",
        number: 5,
        title: "App Lab: set up and first app",
        blurb: "Install Arduino App Lab, connect the board, and run a first app that blinks an LED.",
      },
      {
        slug: "programming-motors",
        file: "electronics-6-programming.md",
        number: 6,
        title: "Programming the motors",
        blurb: "Four short sketches: step a motor with pulses, ramp its speed, home a joint on a limit switch, and move the servo.",
      },
      {
        slug: "python-bridge",
        file: "electronics-7-python.md",
        number: 7,
        title: "Python control with the Bridge",
        blurb: "Command all four joints and the gripper from Python on the board, with the app the rest of the course builds on.",
      },
      {
        slug: "ssh",
        file: "electronics-8-ssh.md",
        number: 8,
        title: "SSH and the command line",
        blurb: "Log in to the board over the USB cable, and run, stop and read the logs of apps from a terminal.",
      },
      {
        slug: "laptop",
        file: "electronics-9-laptop.md",
        number: 9,
        title: "Working from your laptop",
        blurb: "Keep your apps on your laptop, edit them in any editor, run them on the board over USB, share them with Git and GitHub, and let Claude Code or Codex do the same.",
      },
    ],
  },
};

// Every guide page by its Markdown file's path in the repo ("CAD/docs/assembly-1-gearbox.md"),
// with the page's path on the site ("assembly/gearbox/"). The overview has no chapter.
export const pages = new Map(
  Object.values(guides).flatMap((guide) => [
    [`${guide.dir}/${guide.overview}`, { guide, route: `${guide.route}/` }],
    ...guide.chapters.map((chapter) => [
      `${guide.dir}/${chapter.file}`,
      { guide, chapter, route: `${guide.route}/${chapter.slug}/` },
    ]),
  ]),
);

// Repo folders searched for animations: an MP4 beside a PNG of the same name (see
// rehype-guide.mjs and src/pages/media/[...file].ts).
export const MEDIA_ROOTS = ["figs", "docs"];
