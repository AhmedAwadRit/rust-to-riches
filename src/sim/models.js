// The cars. `clean` is what a tidy, sorted, average-mileage example sells for.
// `parts` scales part prices. `wants` is what buyers of this kind of car care about.
export const MODELS = {
  pico: {
    id: 'pico', make: 'Fazzari', name: 'Pico', kind: 'City hatch', years: [1986, 1996], clean: 3100, parts: 0.65,
    engine: 'i4', tier: 0, rustProne: 1.25, tags: ['small', 'cheap'],
    note: 'Forty-five horsepower and a parking space anywhere. Rusts if you say "rain" near it.',
    colors: ['#c8443a', '#e9e4d6', '#3f7fae', '#e0b13a', '#5b8f6a'],
  },
  loaf: {
    id: 'loaf', make: 'Kasai', name: 'Loaf', kind: 'Micro van', years: [1988, 1999], clean: 4300, parts: 0.7,
    engine: 'i4', tier: 0, rustProne: 1.0, tags: ['small', 'work'],
    note: 'A bread box with a clutch. Tradespeople fight over straight ones.',
    colors: ['#eceae2', '#8fb7c4', '#d9d2a8', '#4b6f7f'],
  },
  wagon: {
    id: 'wagon', make: 'Vollmer', name: '240 Wagon', kind: 'Wagon', years: [1983, 1993], clean: 5600, parts: 0.85,
    engine: 'i4', tier: 1, rustProne: 0.75, tags: ['family', 'work'],
    note: 'Built like a filing cabinet. Will do 300,000 miles if someone changed the oil.',
    colors: ['#7c2f34', '#2f4a63', '#d8d3c4', '#53604a', '#a99a78'],
  },
  hauler: {
    id: 'hauler', make: 'Stallard', name: 'Hauler', kind: 'Pickup', years: [1982, 1997], clean: 7200, parts: 0.9,
    engine: 'v8', tier: 1, rustProne: 1.1, tags: ['work'],
    note: 'The bed has carried everything except good intentions.',
    colors: ['#2e5f8a', '#a33a2c', '#e6e2d8', '#3e5a48', '#b48a4e'],
  },
  sedan: {
    id: 'sedan', make: 'Bremer', name: '320', kind: 'Sedan', years: [1984, 1994], clean: 8200, parts: 1.2,
    engine: 'i4', tier: 1, rustProne: 0.95, tags: ['family', 'fast'],
    note: 'Everybody wanted one. Everybody then paid for one twice.',
    colors: ['#20262c', '#a8adb0', '#8d2a2a', '#28527a', '#e8e6de'],
  },
  sprint: {
    id: 'sprint', make: 'Kasai', name: 'Sprint GT', kind: 'Coupe', years: [1989, 1998], clean: 12800, parts: 1.05,
    engine: 'i4', tier: 2, rustProne: 1.1, tags: ['fast'],
    note: 'Light, square and sideways. Finding one nobody has crashed is the whole job.',
    colors: ['#e9e7df', '#c33b2e', '#2b2f36', '#d7b23c', '#3a7a78'],
  },
  brute: {
    id: 'brute', make: 'Stallard', name: 'Brute', kind: 'Muscle coupe', years: [1968, 1974], clean: 27500, parts: 1.45,
    engine: 'v8', tier: 3, rustProne: 1.2, tags: ['fast', 'classic'],
    note: 'Seven litres to do the work of two. Nobody has ever minded.',
    colors: ['#c9601f', '#1f2a36', '#8e1f24', '#3d6b45', '#d8c23a'],
  },
  cuneo: {
    id: 'cuneo', make: 'Fazzari', name: 'Cuneo', kind: 'Supercar', years: [1981, 1989], clean: 98000, parts: 4.2,
    engine: 'v8', tier: 4, rustProne: 1.3, tags: ['fast', 'classic'],
    note: 'The poster on the wall. The bills are on the other side of the poster.',
    colors: ['#c4231f', '#e6c02e', '#efece4', '#20242a'],
  },
};
export const MODEL_LIST = Object.values(MODELS);
export const fullName = (car) => `${MODELS[car.model].make} ${MODELS[car.model].name}`;
