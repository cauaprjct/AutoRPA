# AutoRPA Studio - Frontend

Modern, professional frontend for AutoRPA Studio built with Next.js 15, React 19, TypeScript, and Tailwind CSS.

## Tech Stack

- **Framework**: Next.js 15 (App Router)
- **UI Library**: React 19
- **Language**: TypeScript 5
- **Styling**: Tailwind CSS 4
- **Component Library**: shadcn/ui (Radix UI)
- **Workflow Builder**: React Flow (@xyflow/react)
- **Animations**: Framer Motion
- **Validation**: Zod
- **State Management**: React Context + Hooks

## Project Structure

```
frontend/
├── app/                    # Next.js App Router
│   ├── layout.tsx         # Root layout
│   ├── page.tsx           # Home page
│   └── globals.css        # Global styles with Tailwind
├── components/            # Shared components
│   └── ui/               # shadcn/ui components
├── features/             # Feature modules (feature-first architecture)
│   ├── auth/            # Authentication feature
│   │   ├── components/  # Auth-specific components
│   │   ├── hooks/       # Auth-specific hooks
│   │   ├── services/    # Auth API services
│   │   └── types/       # Auth TypeScript types
│   ├── workflows/       # Workflow builder feature
│   │   ├── components/  # Workflow components
│   │   ├── hooks/       # Workflow hooks
│   │   ├── services/    # Workflow API services
│   │   └── types/       # Workflow TypeScript types
│   └── executions/      # Execution monitoring feature
│       ├── components/  # Execution components
│       ├── hooks/       # Execution hooks
│       ├── services/    # Execution API services
│       └── types/       # Execution TypeScript types
├── lib/                 # Utilities and helpers
│   ├── animations/      # Framer Motion variants
│   └── utils.ts         # Utility functions
└── public/              # Static assets

```

## Path Aliases

The following path aliases are configured in `tsconfig.json`:

- `@/*` - Root directory
- `@/components/*` - Components directory
- `@/features/*` - Features directory
- `@/lib/*` - Library/utilities directory

## Styling

### Tailwind CSS

The project uses Tailwind CSS 4 with custom configuration:

- **Design System**: shadcn/ui with Nova preset
- **Dark Mode**: Supported with `.dark` class
- **Custom Colors**: Defined in `globals.css` using CSS variables
- **Responsive Breakpoints**: Mobile (375px), Tablet (768px), Desktop (1920px)

### Glassmorphism Utilities

Custom glassmorphism utility classes are available:

- `.glass` - Basic glassmorphism effect
- `.glass-card` - Enhanced glassmorphism for cards
- `.glass-panel` - Subtle glassmorphism for panels

### Animation Utilities

Custom animation classes:

- `.animate-fade-in` - Fade in animation
- `.animate-slide-in` - Slide in from top
- `.animate-scale-up` - Scale up animation

## Framer Motion

Animation variants are defined in `lib/animations/variants.ts`:

- `fadeIn` - Fade in/out
- `slideIn` - Slide in from top
- `slideInLeft` - Slide in from left
- `slideInRight` - Slide in from right
- `scaleUp` - Scale up
- `stagger` - Stagger children
- `bounce` - Bounce effect
- `rotate` - Rotate animation

## Development

### Prerequisites

- Node.js 20+
- npm or pnpm

### Install Dependencies

```bash
npm install
```

### Run Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

### Build for Production

```bash
npm run build
```

### Start Production Server

```bash
npm run start
```

### Linting

```bash
npm run lint
```

## Environment Variables

Create a `.env.local` file in the frontend directory:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

## Features

### Implemented

- ✅ Next.js 15 with App Router
- ✅ TypeScript configuration
- ✅ Tailwind CSS with custom theme
- ✅ shadcn/ui component library
- ✅ React Flow for workflow builder
- ✅ Framer Motion for animations
- ✅ Zod for validation
- ✅ Feature-first folder structure
- ✅ Path aliases
- ✅ Glassmorphism utilities
- ✅ Animation variants

### Coming Soon

- 🔄 Authentication pages
- 🔄 Visual workflow builder
- 🔄 Execution monitoring dashboard
- 🔄 Dark mode toggle
- 🔄 API client
- 🔄 WebSocket integration

## Contributing

Follow the project's coding standards:

- Use TypeScript for all new files
- Follow the feature-first architecture
- Use shadcn/ui components when possible
- Apply glassmorphism effects for modern UI
- Use Framer Motion for animations
- Validate forms with Zod

## License

MIT
