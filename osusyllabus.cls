%% ============================================================================
%% osusyllabus.cls -- one look, one set of policies, for every CS syllabus
%%
%%   \documentclass{osusyllabus}               % see README.md and template.tex
%%   \documentclass[accent=hightide]{osusyllabus}
%%
%% Course files hold only course facts and course-specific prose. Everything
%% that is the same in every course lives in four shared files next to this
%% class, so it is edited once:
%%   instructor.tex  your name, office, email ...      (loaded automatically)
%%   policies.tex    communication, late work, integrity, AI   (\coursepolicies)
%%   university.tex  OSU-required and support statements  (\universitystatements)
%%
%% Build with ./build.sh (TeX Live 2022+), latexmk, or Overleaf (pdfLaTeX).
%% Two passes are needed: the "Graded Components" table is filled from the
%% component environments through the .aux file.
%% ============================================================================
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{osusyllabus}[2026/11/20 v1.0 OSU course syllabus]

%% ------------------------------------------------------------------ options
\RequirePackage{pgfkeys,etoolbox}
\def\syl@accentname{beaver}
\DeclareOption*{%
  \def\syl@opt{\CurrentOption}%
  \expandafter\syl@parseopt\CurrentOption=\relax=\@nil}
\def\syl@parseopt#1=#2=#3\@nil{%
  \def\syl@tmp{#1}\def\syl@acc{accent}%
  \ifx\syl@tmp\syl@acc \def\syl@accentname{#2}%
  \else\PassOptionsToClass{#1}{article}\fi}
\ProcessOptions\relax
\LoadClass[11pt,letterpaper]{article}

%% ------------------------------------------------------------------ packages
\RequirePackage[letterpaper,margin=0.85in,top=0.8in,bottom=0.9in,headheight=14pt]{geometry}
\RequirePackage[T1]{fontenc}
\RequirePackage[utf8]{inputenc}
\DeclareUnicodeCharacter{03A9}{\ensuremath{\Omega}}% Greek letters in official outcomes (outcomes/cs325.tex)
\DeclareUnicodeCharacter{03B8}{\ensuremath{\theta}}
\RequirePackage{libertinus}
\RequirePackage[dvipsnames,svgnames,table]{xcolor}
\RequirePackage{tikz}
\RequirePackage[most]{tcolorbox}
\RequirePackage{tabularx,array,tabularray,enumitem,needspace}
\RequirePackage{xfp}
\RequirePackage{fontawesome5}
\RequirePackage{titlesec}
\RequirePackage{fancyhdr,lastpage}
\RequirePackage{microtype}
\RequirePackage{hyperref}
\RequirePackage{bookmark}

%% ------------------------------------------------------------------ colors
%% OSU brand palette (same values as Soundbendor-Lab-Template/osucolors.sty)
\definecolor{beaver}      {HTML}{D73F09}
\definecolor{paddletail}  {HTML}{000000}
\definecolor{pinestand}   {HTML}{4A773C}
\definecolor{hightide}    {HTML}{00859B}
\definecolor{stratosphere}{HTML}{006A8E}
\definecolor{roguewave}   {HTML}{0D5257}
\definecolor{starcanvas}  {HTML}{003B5C}
\definecolor{crater}      {HTML}{8E9089}
\definecolor{sylfill}     {HTML}{8A4B00}   % [INSTRUCTOR: ...] fill-ins (7:1 on white)
\colorlet{SYLFILL}{sylfill}                     % same, for fill-ins inside \MakeUppercase
\colorlet{beaversoft}{beaver!85!white}         % softened Beaver Orange (#DD5C2E)
\colorlet{sylaccent}{\syl@accentname}          % headings, rules, badges
\colorlet{sylaccentdark}{sylaccent}           % one orange everywhere (kept as a name for tweaks)
\colorlet{sylink}{black!85}                    % body text
\colorlet{sylmuted}{black!55}                  % labels, footers
\colorlet{sylpanel}{black!4}                   % shaded boxes
\colorlet{sylline}{black!18}                   % hairlines
\color{sylink}

\hypersetup{colorlinks=true,linkcolor=sylaccentdark,urlcolor=sylaccentdark,
  pdfcreator={osusyllabus.cls},bookmarksopen=true}

%% ------------------------------------------------------------------ fields
%% \syl@field{name} makes \name{value} store into \syl@name (empty by default).
\newcommand\syl@field[1]{%
  \expandafter\def\csname syl@#1\endcsname{}%
  \expandafter\newcommand\csname #1\endcsname[1]{\expandafter\def\csname syl@#1\endcsname{##1}}}
\syl@field{coursenumber}   % CS 434
\syl@field{coursetitle}    % Machine Learning & Data Mining
\syl@field{tagline}        % Data, Algorithms & Modeling
\syl@field{term}           % Winter 2026
\syl@field{sectionnumber}  % 501
\syl@field{credits}        % 4
\syl@field{meetings}       % Tue & Thu 9:00--9:50 am
\syl@field{location}       % Tykeson Hall 207
\syl@field{instructor}
\syl@field{pronouns}
\syl@field{office}
\syl@field{officehours}
\syl@field{email}
\syl@field{altemail}
\syl@field{discussion}     % Discord
\syl@field{campus}
\syl@field{department}
\syl@field{revision}
\def\syl@prerequisites{None}
\newcommand\prerequisites[1]{\def\syl@prerequisites{#1}}
\def\syl@sitename{Canvas}\def\syl@siteurl{https://canvas.oregonstate.edu}
\newcommand\coursesite[2]{\def\syl@sitename{#1}\def\syl@siteurl{#2}}
\newcommand\revisiontoday{\the\year-\two@digits{\the\month}-\two@digits{\the\day}}
\def\syl@revision{\revisiontoday}

%% Public read-only accessors, handy inside prose and the shared files.
\newcommand\thecoursenumber{\syl@coursenumber}
\newcommand\thecoursetitle{\syl@coursetitle}
\newcommand\theterm{\syl@term}
\newcommand\thediscussion{\syl@discussion}
\newcommand\thecoursesite{\href{\syl@siteurl}{\syl@sitename}}
\newcommand\finalexamschedule[1][final exam schedule]{%
  \href{https://registrar.oregonstate.edu/exams/final-examination-schedule}{#1}}

%% ------------------------------------------------------------------ switches
%% \syllabusset{key=value, ...}  -- course-level choices used by policies.tex
\newif\ifsyl@aimaterials
\newif\ifsyl@aifeedback
\def\syl@ailevel{none}
\def\syl@aimay{}\def\syl@aimaynot{}
\def\syl@policiesfile{policies}
\def\syl@aidetails{}% not \long, so \ifx...\@empty can test it
\pgfkeys{/syl/.is family,/syl,
  ai/.store in=\syl@ailevel,                 % none | minor | assignment | encouraged | custom | all
  policies/.store in=\syl@policiesfile,      % file printed by \coursepolicies (default policies.tex)
  ai may/.store in=\syl@aimay,               % minor: what AI may be used for
  ai may not/.store in=\syl@aimaynot,        % minor: what AI may not be used for
  ai instructor materials/.is if=syl@aimaterials,
  ai instructor feedback/.is if=syl@aifeedback,
}
\newcommand\syllabusset[1]{\pgfkeys{/syl,#1}}
\newcommand\aidetails[1]{\long\def\syl@aidetails{#1}}
%% \syl@ailevelis{level}{text}{else}: text when the course's AI level is `level`, or when it is `all` (the
%% generic syllabus prints every level for the instructor to choose from).
\newcommand\syl@ailevelis[3]{\ifdefstring{\syl@ailevel}{#1}{#2}{\ifdefstring{\syl@ailevel}{all}{#2}{#3}}}
%% \fillin{what}: a visible [INSTRUCTOR: what] mark for a generic syllabus (generic.tex).
\NewDocumentCommand\fillin{m}{{\sffamily\bfseries\color{sylfill}[INSTRUCTOR: #1]}}
\AtBeginDocument{\pdfstringdefDisableCommands{\def\fillin#1{[#1]}}}
%% \courseoutcomes{cs162}: the official outcomes in outcomes/cs162.tex (\item lines), in the outcomes box.
\newcommand\courseoutcomes[2][]{\begin{outcomes}[#1]\input{outcomes/#2.tex}\end{outcomes}}
\input{instructor.tex}% shared instructor facts; a course file may override any of them

%% ------------------------------------------------------------------ headings
\setcounter{secnumdepth}{0}
\titleformat{\section}{\needspace{5\baselineskip}\sffamily\Large\bfseries\color{sylaccentdark}}{}{0pt}{}
  [{\vspace{-4pt}\color{sylaccent}\titlerule[0.8pt]}]
\titlespacing*{\section}{0pt}{16pt}{8pt}
\titleformat{\subsection}{\needspace{3\baselineskip}\sffamily\large\bfseries\color{sylink}}{}{0pt}{}
\titlespacing*{\subsection}{0pt}{10pt}{-2pt}
\titleformat{\subsubsection}[runin]{\sffamily\bfseries\color{sylink}}{}{0pt}{}[.]
\titlespacing*{\subsubsection}{0pt}{6pt}{0.6em}

\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt plus 1pt}
\setlist{itemsep=1pt,topsep=2pt,parsep=1pt}
\setlist[itemize]{label=\textcolor{sylaccent}{\small\textbullet}}
\renewcommand\UrlFont{\normalfont}

%% ------------------------------------------------------------------ page style
\pagestyle{fancy}\fancyhf{}
\renewcommand\headrulewidth{0pt}
\fancyfoot[L]{\sffamily\footnotesize\color{sylmuted}\syl@coursenumber\enspace\textperiodcentered\enspace
  \syl@coursetitle\enspace\textperiodcentered\enspace\syl@term}
\fancyfoot[R]{\sffamily\footnotesize\color{sylmuted}Page \thepage\ of \pageref*{LastPage}}
%% The revision date is for the instructor's records: a tiny gray line after the last section.
\newcommand\syl@revline{\par\nopagebreak\vspace{14pt}\hfill{\sffamily\tiny\color{black!30}rev.\ \syl@revision}\par}

\AtBeginDocument{\hypersetup{pdftitle={\syl@coursenumber\space\syl@coursetitle\space Syllabus (\syl@term)},
  pdfauthor={\syl@instructor}}}

%% ------------------------------------------------------------------ header
\newcommand\syl@row[4]{% icon, label, value, field macro that must be non-empty
  \ifx#4\@empty\expandafter\@gobble\else\expandafter\@firstofone\fi
  {\makebox[1.1em][c]{\color{sylaccent}\footnotesize#1}\enspace
   {\sffamily\small\bfseries #2}\enspace & #3\\[1.5pt]}}
\newcommand\syl@emails{%
  \href{mailto:\syl@email}{\nolinkurl{\syl@email}}%
  \ifx\syl@altemail\@empty\else\newline\href{mailto:\syl@altemail}{\nolinkurl{\syl@altemail}}\fi}
\newcommand\syl@infotable[1]{%
  \small\renewcommand\arraystretch{1.05}%
  \begin{tabular}{@{}ll@{}}#1\end{tabular}}% one line per item: an overlong value gives an overfull warning
\newcommand\syl@cardhead[1]{{\sffamily\scriptsize\bfseries\color{sylmuted}\MakeUppercase{#1}}\par\vspace{3pt}}

%% Course number + title on one line: 24pt, scaled down (to at least 17pt) when too long.
\newsavebox\syl@titlebox
\newcommand\syl@titletext{\textcolor{sylaccent}{\syl@coursenumber}\enspace{\color{sylink}\syl@coursetitle}}
\newcommand\syl@titleline{%
  \sbox\syl@titlebox{\sffamily\bfseries\fontsize{24}{28}\selectfont\syl@titletext}%
  \ifdim\wd\syl@titlebox>\linewidth
    \edef\syl@tsize{\fpeval{max(17, floor(24*\strip@pt\linewidth/\strip@pt\wd\syl@titlebox, 1))}}%
  \else\def\syl@tsize{24}\fi
  {\raggedright\sffamily\bfseries\fontsize{\syl@tsize}{\fpeval{\syl@tsize*1.17}}\selectfont
    \syl@titletext\par}}
\newcommand\makesyllabusheader{%
  \thispagestyle{fancy}%
  {\sffamily\footnotesize\color{sylmuted}\MakeUppercase{\syl@campus}%
    \ifx\syl@department\@empty\else\enspace\textperiodcentered\enspace\MakeUppercase{\syl@department}\fi
    \hfill\textcolor{sylaccentdark}{\bfseries\MakeUppercase{\syl@term}}\par}%
  \vspace{6pt}%
  \syl@titleline

  \ifx\syl@tagline\@empty\else
    \vspace{3pt}{\Large\scshape\color{black!65}\textls[40]{\syl@tagline}\par}%
  \fi
  \vspace{-3pt}{\color{sylaccent}\rule{\linewidth}{1.2pt}}\par\vspace{2pt}%
  \begin{tcolorbox}[enhanced,colback=sylpanel,frame hidden,arc=2pt,
      left=6pt,right=4pt,top=6pt,bottom=4pt,sidebyside,sidebyside gap=6pt,lefthand ratio=0.5,
      sidebyside align=top seam,
      segmentation hidden]
    \syl@cardhead{Course}%
    \syl@infotable{%
      \syl@row{\faHashtag}{Section}{\syl@sectionnumber\ifx\syl@credits\@empty\else\enspace\textperiodcentered\enspace\syl@credits\ credits\fi}\syl@sectionnumber
      \syl@row{\faCalendar*[regular]}{Meets}{\syl@meetings}\syl@meetings
      \syl@row{\faMapMarker*}{Where}{\syl@location}\syl@location
      \syl@row{\faLayerGroup}{Prereqs}{\syl@prerequisites}\syl@prerequisites
      \syl@row{\faLaptop}{Website}{\href{\syl@siteurl}{\syl@sitename}}\syl@sitename
    }%
    \tcblower
    \syl@cardhead{Instructor}%
    \syl@infotable{%
      \syl@row{\faUser*}{Name}{\syl@instructor\ifx\syl@pronouns\@empty\else\ {\color{sylmuted}(\syl@pronouns)}\fi}\syl@instructor
      \syl@row{\faDoorOpen}{Office}{\syl@office}\syl@office
      \syl@row{\faClock[regular]}{Hours}{\syl@officehours}\syl@officehours
      \syl@row{\faEnvelope[regular]}{Email}{\syl@emails}\syl@email
      \syl@row{\faComments[regular]}{Questions}{\syl@discussion}\syl@discussion
    }%
  \end{tcolorbox}%
  \vspace{2pt}}

%% ------------------------------------------------------------------ description
%% \catalogdescription{...}  official catalog text (required by OSU policy)
\newcommand\catalogdescription[1]{%
  #1\enspace\mbox{\sffamily\footnotesize\color{sylmuted}(OSU Catalog)}\par}

%% \begin{bigquestions} ... \end{bigquestions}  the questions the course answers
%% \begin{bigquestions} One high-level question. \end{bigquestions}
%% Centered, one size up, in italics, between two short orange rules on the same line.
%% A question too long for one line becomes a centered paragraph without the rules.
\newsavebox\syl@qbox
\newcommand\syl@qrule{{\color{sylaccent}\rule[0.55ex]{2em}{0.8pt}}}
\NewDocumentEnvironment{bigquestions}{+b}{%
  \par\vspace{4pt}%
  \sbox\syl@qbox{\large\itshape\color{black!72}\ignorespaces#1\unskip}%
  \ifdim\dimexpr\wd\syl@qbox+6em\relax<\linewidth
    \noindent\makebox[\linewidth][c]{\syl@qrule\hspace{1em}\usebox\syl@qbox\hspace{1em}\syl@qrule}\par
  \else
    {\centering\large\itshape\color{black!72}#1\par}%
  \fi
  \vspace{2pt}}{}

%% ------------------------------------------------------------------ outcomes
%% \begin{outcomes} \item ... \abet{1, 6} ... \end{outcomes}
%% Gray box, numbered LO1, LO2, ... When any outcome uses \abet, the box gets right-hand
%% columns ("Bloom" if any \abet[level] is used, then "ABET"); outcome text never runs into
%% them. Which columns exist is recorded in the .aux file, so it needs the usual two passes.
%% An optional [intro sentence] prints above the list.
\newtcolorbox{syl@outcomesbox}{enhanced,breakable,colback=sylpanel,colframe=sylpanel,
  borderline west={3pt}{0pt}{sylaccent},arc=0pt,outer arc=0pt,
  left=12pt,right=10pt,top=8pt,bottom=6pt,before skip=16pt,after skip=10pt}
\newif\ifsyl@abet          % an \abet was used in the current box (prints the key)
\newif\ifsyl@abetcol       % this document's outcome boxes have an ABET column (from .aux)
\newif\ifsyl@bloomcol      % ... and a Bloom column
\newcommand\syl@usesabet{\global\syl@abetcoltrue}
\newcommand\syl@usesbloom{\global\syl@bloomcoltrue}
\newlength\syl@abetw  \setlength\syl@abetw{3.4em}
\newlength\syl@bloomw \setlength\syl@bloomw{3.2em}
\newlength\syl@colgap \setlength\syl@colgap{0.6em}
\newlength\syl@cols
\newcounter{syl@lobox}
%% Tags are written to the .aux by \abet and placed by the item label, so they sit on the
%% first line of each outcome even though \abet is written at its end.
\newcommand\syl@settag[3]{\expandafter\gdef\csname syl@tag@#1\endcsname{#2}%
  \expandafter\gdef\csname syl@tagb@#1\endcsname{#3}}
\protected\def\syl@tagcols{% called from the label of item \value{enumi}
  \edef\syl@key{\arabic{syl@lobox}-\arabic{enumi}}%
  \rlap{\hspace{\labelsep}\hspace{\linewidth}\hspace{\syl@colgap}%
    \normalfont\footnotesize\color{sylmuted}%
    \ifsyl@bloomcol\makebox[\syl@bloomw][c]{\csname syl@tagb@\syl@key\endcsname}\fi
    \ifsyl@abetcol\makebox[\syl@abetw][c]{\csname syl@tag@\syl@key\endcsname}\fi}}
\newcommand\syl@colhead[1]{{\sffamily\scriptsize\bfseries\color{sylmuted}\MakeUppercase{#1}}}
\newenvironment{outcomes}[1][]{%
  \stepcounter{syl@lobox}%
  \setlength\syl@cols{0pt}%
  \ifsyl@abetcol\addtolength\syl@cols{\dimexpr\syl@colgap+\syl@abetw}\fi
  \ifsyl@bloomcol\addtolength\syl@cols{\syl@bloomw}\fi
  \needspace{6\baselineskip}%
  \phantomsection\pdfbookmark[1]{Learning Outcomes}{outcomes}%
  \begin{syl@outcomesbox}%
  {\sffamily\Large\bfseries\color{sylaccentdark}\faBullseye\enspace Learning Outcomes\hfill
    \ifsyl@bloomcol\makebox[\syl@bloomw][c]{\syl@colhead{Bloom}}\fi
    \ifsyl@abetcol\makebox[\syl@abetw][c]{\syl@colhead{ABET}}\fi\par}\vspace{4pt}%
  \IfBlankF{#1}{#1\par}%
  \begin{enumerate}[label={\sffamily\bfseries\small\color{sylaccentdark}LO\arabic*}\syl@tagcols,
      ref=LO\arabic*,
      leftmargin=2.7em,labelsep=0.6em,itemsep=1.5pt,topsep=2pt,rightmargin=\syl@cols]}
  {\end{enumerate}%
   \ifsyl@abet\par\nopagebreak\vspace{2pt}{\footnotesize\color{sylmuted}\abetkey\par}\fi
   \end{syl@outcomesbox}\global\syl@abetfalse}

%% \abet{1, 6}  or  \abet[3]{1, 2}  -- ABET CAC student outcomes an LO supports, and
%% optionally its Bloom's taxonomy level. Printed in the right-hand columns on the item's
%% first line; using it adds the \abetkey line at the bottom of the box.
\NewDocumentCommand\abet{o m}{%
  \global\syl@abettrue
  \if@filesw\immediate\write\@auxout{\string\syl@usesabet}%
    \IfValueT{#1}{\immediate\write\@auxout{\string\syl@usesbloom}}\fi
  \if@filesw\protected@write\@auxout{}{\string\syl@settag{\arabic{syl@lobox}-\arabic{enumi}}%
    {\unexpanded{#2}}{\IfValueT{#1}{\unexpanded{#1}}}}\fi
  \ignorespaces}
%% \lotag{text}  any other small gray annotation at the end of an outcome
\newcommand\lotag[1]{\unskip\nobreak\hfill\mbox{\footnotesize\color{sylmuted}(#1)}}
\newcommand\abetkey{ABET student outcomes: 1~analysis\,\textperiodcentered\,2~design \&
  implementation\,\textperiodcentered\,3~communication\,\textperiodcentered\,4~ethics\,\textperiodcentered\,5~teamwork\,\textperiodcentered\,6~CS fundamentals}

%% ------------------------------------------------------------------ materials
%% \begin{materials} \required ... \recommended ... \optional ... \technology ... \end{materials}
%% Three tiers for books and readings, listed in that order, then \technology for laptops,
%% accounts, and software. OSU requires each resource to be marked required or not;
%% "recommended" and "optional" are both not required, and \technology items should say
%% in their text that students need them (e.g., "You need a laptop with Python 3.").
%% All three badges have the same width (that of the longest word) so the text lines up.
\newlength\syl@badgew
\newcommand\syl@badgefont{\sffamily\scriptsize\bfseries}
\newcommand\syl@badge[2]{% fill style, text
  \tcbox[on line,boxsep=0pt,left=3pt,right=3pt,top=1.5pt,bottom=1pt,arc=1.5pt,boxrule=0.5pt,#1]%
    {\makebox[\syl@badgew][c]{\syl@badgefont\MakeUppercase{#2}}}}
\newcommand\requiredbadge{\syl@badge{colback=sylaccent,colframe=sylaccent,colupper=white}{Required}}
\newcommand\recommendedbadge{\syl@badge{colback=sylaccent!12,colframe=sylaccent!70,colupper=sylaccentdark}{Recommended}}
\newcommand\technologybadge{\syl@badge{colback=black!62,colframe=black!62,colupper=white}{Technology}}
\newcommand\optionalbadge{\syl@badge{colback=white,colframe=sylmuted,colupper=sylmuted}{Optional}}
\newlength\syl@badgebox
\newenvironment{materials}{%
  \settowidth\syl@badgew{\syl@badgefont RECOMMENDED}%
  \settowidth\syl@badgebox{\requiredbadge}%
  \begin{list}{}{\setlength\labelwidth{\syl@badgebox}\setlength\labelsep{0.6em}%
    \setlength\leftmargin{\dimexpr\syl@badgebox+0.6em\relax}%
    \setlength\itemsep{3pt}\setlength\topsep{3pt}\setlength\parsep{2pt}}%
  \def\required{\item[\requiredbadge]}%
  \def\recommended{\item[\recommendedbadge]}%
  \def\optional{\item[\optionalbadge]}%
  \def\technology{\item[\technologybadge]}}
  {\end{list}}

%% ------------------------------------------------------------------ grading
%% \begin{component}{Name}[count]{weight}  description  \end{component}
%% Each component prints its description where it is written and adds a row to
%% \gradingsummary (via the .aux file, so it can appear earlier in the document).
\def\syl@rows{}\def\syl@wsum{0}\newif\ifsyl@haverows
\newcommand\syl@addrow[3]{%
  \global\syl@haverowstrue
  \gappto\syl@rows{#1 & \ifx\relax#2\relax\textcolor{sylmuted}{--}\else#2\fi & #3\,\%\\}%
  \xdef\syl@wsum{\fpeval{\syl@wsum+(#3)}}}
%% The weight sits in a right-hand column; the description is kept out of that column.
\newlength\syl@pctcol \setlength\syl@pctcol{4em}
\NewDocumentEnvironment{component}{m O{} m}{%
  \protected@write\@auxout{}{\string\syl@addrow{\unexpanded{#1}}{\unexpanded{#2}}{#3}}%
  \subsection[#1]{#1\hfill\makebox[\syl@pctcol][r]{\normalsize\color{sylaccentdark}#3\,\%}}%
  \begin{list}{}{\setlength\leftmargin{0pt}\setlength\rightmargin{\syl@pctcol}%
    \setlength\topsep{0pt}\setlength\partopsep{0pt}\setlength\parsep{\parskip}%
    \setlength\listparindent{0pt}\setlength\itemindent{0pt}}\item\relax}
  {\end{list}}
\AtEndDocument{\let\syl@addrow\@gobblethree}% the aux file is read again at the end

%% \activelearning  the shared description of how class meetings work.
\newcommand\activelearning{%
  This course is not based on passive lecture; expect to be present, engaged, and participating.
  Class meetings combine:
  \begin{itemize}
    \item \textbf{Discussion:} we discuss the important concepts for the day.
    \item \textbf{Demonstration:} I demonstrate the concepts and work for the day.
    \item \textbf{Collaboration:} you work together to investigate and implement solutions.
  \end{itemize}}

%% Standard component every course shares.
%% Per-course hooks in the shared policies: \renewcommand them in csNNN.tex, never edit policies.tex per course.
\newcommand\lateexceptions{Only
  in-class activities (graded for taking part) and exams can't be made up late.}
\newcommand\drillquiznote{Some courses also give assessment quizzes with limited attempts.}
\newcommand\collaborationnotes{}% course rules by type of work, printed after "no hands"

\newcommand\profdev[1]{%
  \begin{component}{Professional Development}[--]{#1}
  To support your success after graduating from the computer science program, the curriculum
  includes professional development opportunities each term. These opportunities directly
  contribute to gaining work experience before graduation and further distinguish you as a
  graduate of the program. The quiz and each accomplishment count equally. One event cannot count for two
  accomplishments. For the résumé accomplishment only, you may use AI résumé tools such as VMock or Rezi,
  including wording they suggest that is true about you, with no disclosure or citation needed, even where
  this course otherwise limits AI use. See Canvas.
  \end{component}}

%% The grading scale used by every course; redefine \gradingscale to change it.
\newcommand\gradingscale{%
  93--100 & A  & 73--76 & C  \\
  90--92  & A$-$ & 70--72 & C$-$ \\
  87--89  & B+ & 67--69 & D+ \\
  83--86  & B  & 63--66 & D  \\
  80--82  & B$-$ & 60--62 & D$-$ \\
  77--79  & C+ & 0--59  & F  \\}

\newcommand\syl@th[1]{\leavevmode{\sffamily\footnotesize\bfseries\color{sylmuted}\MakeUppercase{#1}}}
\newcommand\gradingsummary[1][]{%
  \begin{tcolorbox}[enhanced,colback=white,colframe=sylline,boxrule=0.6pt,arc=2pt,
      left=8pt,right=8pt,top=6pt,bottom=6pt,before skip=8pt,after skip=10pt,
      sidebyside,sidebyside align=top seam,lefthand ratio=0.58,sidebyside gap=16pt,
      segmentation style={sylline,line width=0.6pt}]
    {\sffamily\bfseries\color{sylaccentdark}\faChartPie\enspace Graded Components\par}\vspace{4pt}%
    \small\renewcommand\arraystretch{1.15}%
    \ifsyl@haverows
      \rowcolors{2}{}{sylpanel}%
      \begin{tabularx}{\linewidth}{@{}X c r@{}}
        \syl@th{Component} & \syl@th{Count} & \syl@th{Weight}\\\hline
        \syl@rows\hline
        \hiderowcolors\textbf{Total} & & \textbf{\syl@wsum\,\%}\\
      \end{tabularx}%
      \ifdim\fpeval{\syl@wsum}pt=100pt\else
        \par\textcolor{red}{\faExclamationTriangle\ Weights add up to \syl@wsum\,\%, not 100\,\%.}%
        \ClassWarningNoLine{osusyllabus}{Grading weights add up to \syl@wsum\%}%
      \fi
    \else
      \textcolor{sylmuted}{(Run LaTeX again to fill in the grading table.)}%
    \fi
    \par #1%
    \tcblower
    {\sffamily\bfseries\color{sylaccentdark}\faGraduationCap\enspace Grading Scale\par}\vspace{4pt}%
    \small\renewcommand\arraystretch{1.15}%
    \begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}r l r l@{}}
      \syl@th{Score} & \syl@th{Grade} & \syl@th{Score} & \syl@th{Grade}\\\hline
      \gradingscale
    \end{tabular*}\par\vspace{3pt}
    {\footnotesize\color{sylmuted}Scores are percentages of the weighted course total, rounded to the nearest whole number (89.50 becomes 90).}
  \end{tcolorbox}}

%% ------------------------------------------------------------------ term dates
%% calendar.tex defines each term with \osuterm (first day of classes + holidays). When the
%% course's \term is listed there, the schedule's first column (week numbers) also shows the
%% Monday of each week, and a line under the schedule lists the term's holidays.
\ExplSyntaxOn
\cs_new:Npn \syl_jdn:nnn #1#2#3 % year, month, day -> Julian day number (expandable)
  {
    \int_eval:n
      {
        #3 + \int_div_truncate:nn { 153 * ( #2 + 12 * \int_div_truncate:nn { 14 - #2 } { 12 } - 3 ) + 2 } { 5 }
        + 365 * ( #1 + 4800 - \int_div_truncate:nn { 14 - #2 } { 12 } )
        + \int_div_truncate:nn { #1 + 4800 - \int_div_truncate:nn { 14 - #2 } { 12 } } { 4 }
        - \int_div_truncate:nn { #1 + 4800 - \int_div_truncate:nn { 14 - #2 } { 12 } } { 100 }
        + \int_div_truncate:nn { #1 + 4800 - \int_div_truncate:nn { 14 - #2 } { 12 } } { 400 }
        - 32045
      }
  }
\cs_new:Npn \syl_jdn:w #1-#2-#3 \q_stop { \syl_jdn:nnn {#1} {#2} {#3} }
\cs_new:Npn \syl_jdn:n #1 { \syl_jdn:w #1 \q_stop }
\int_new:N \l__syl_a_int \int_new:N \l__syl_b_int \int_new:N \l__syl_c_int
\int_new:N \l__syl_d_int \int_new:N \l__syl_e_int \int_new:N \l__syl_m_int
\tl_new:N \l__syl_date_tl
\clist_const:Nn \c__syl_months_clist {Jan,Feb,Mar,Apr,May,Jun,Jul,Aug,Sep,Oct,Nov,Dec}
\clist_const:Nn \c__syl_days_clist {Sun,Mon,Tue,Wed,Thu,Fri,Sat}
\cs_new_protected:Npn \syl_date_set:nN #1 #2 % JDN -> "Mon 5" style text ("Jan 5") in tl #2
  {
    \int_set:Nn \l__syl_a_int { #1 + 32044 }
    \int_set:Nn \l__syl_b_int { \int_div_truncate:nn { 4 * \l__syl_a_int + 3 } { 146097 } }
    \int_set:Nn \l__syl_c_int { \l__syl_a_int - \int_div_truncate:nn { 146097 * \l__syl_b_int } { 4 } }
    \int_set:Nn \l__syl_d_int { \int_div_truncate:nn { 4 * \l__syl_c_int + 3 } { 1461 } }
    \int_set:Nn \l__syl_e_int { \l__syl_c_int - \int_div_truncate:nn { 1461 * \l__syl_d_int } { 4 } }
    \int_set:Nn \l__syl_m_int { \int_div_truncate:nn { 5 * \l__syl_e_int + 2 } { 153 } }
    \tl_set:Nx #2
      {
        \clist_item:Nn \c__syl_months_clist
          { \l__syl_m_int + 3 - 12 * \int_div_truncate:nn { \l__syl_m_int } { 10 } }
        \exp_not:N \nobreakspace
        \int_eval:n { \l__syl_e_int - \int_div_truncate:nn { 153 * \l__syl_m_int + 2 } { 5 } + 1 }
      }
  }
\cs_new:Npn \syl_weekday:n #1 { \clist_item:Nn \c__syl_days_clist { \int_mod:nn { #1 + 1 } { 7 } + 1 } }
\prop_new:N \g__syl_termstart_prop   % term -> JDN of the first day of classes
\prop_new:N \g__syl_termhol_prop     % term -> \holiday list
\NewDocumentCommand \osuterm { m m +m }
  {
    \prop_gput:Nnx \g__syl_termstart_prop {#1} { \syl_jdn:n {#2} }
    \prop_gput:Nnn \g__syl_termhol_prop {#1} {#3}
  }
\bool_new:N \l__syl_dated_bool
\int_new:N \l__syl_start_int   % first day of classes
\int_new:N \l__syl_week_int    % Monday of week 1
\seq_new:N \l__syl_holjdn_seq  % every holiday date (JDN)
\seq_new:N \l__syl_holtext_seq % "Wed, Nov 11 (Veterans Day)"
\tl_new:N \l__syl_tmpa_tl \tl_new:N \l__syl_tmpb_tl \tl_new:N \l__syl_term_tl
\cs_new_protected:Npn \syl_load_term:
  {
    \tl_set_eq:NN \l__syl_term_tl \syl@term
    \prop_get:NVNTF \g__syl_termstart_prop \l__syl_term_tl \l__syl_tmpa_tl
      {
        \bool_set_true:N \l__syl_dated_bool
        \int_set:Nn \l__syl_start_int { \l__syl_tmpa_tl }
        % weekday: 0 = Mon ... 6 = Sun; week 1 starts on the first Monday on or after day 1
        \int_set:Nn \l__syl_week_int
          { \l__syl_start_int + \int_mod:nn { 7 - \int_mod:nn { \l__syl_start_int } { 7 } } { 7 } }
        \seq_clear:N \l__syl_holjdn_seq \seq_clear:N \l__syl_holtext_seq
        \prop_get:NVN \g__syl_termhol_prop \l__syl_term_tl \l__syl_tmpb_tl
        \cs_set_eq:NN \holiday \syl_holiday:
        \l__syl_tmpb_tl
      }
      { \bool_set_false:N \l__syl_dated_bool }
  }
\int_new:N \l__syl_hola_int \int_new:N \l__syl_holb_int
\NewDocumentCommand \syl_holiday: { m o m }
  {
    \int_set:Nn \l__syl_hola_int { \syl_jdn:n {#1} }
    \int_set:Nn \l__syl_holb_int { \IfValueTF {#2} { \syl_jdn:n {#2} } { \l__syl_hola_int } }
    \int_step_inline:nnn { \l__syl_hola_int } { \l__syl_holb_int } { \seq_put_right:Nn \l__syl_holjdn_seq {##1} }
    \syl_date_set:nN { \l__syl_hola_int } \l__syl_tmpa_tl
    \tl_set:Nx \l__syl_tmpa_tl { \syl_weekday:n { \l__syl_hola_int }, \c_space_tl \exp_not:o \l__syl_tmpa_tl }
    \int_compare:nNnT { \l__syl_holb_int } > { \l__syl_hola_int }
      {
        \syl_date_set:nN { \l__syl_holb_int } \l__syl_tmpb_tl
        \tl_put_right:Nx \l__syl_tmpa_tl
          { \exp_not:N \,--\exp_not:N \, \syl_weekday:n { \l__syl_holb_int }, \c_space_tl \exp_not:o \l__syl_tmpb_tl }
      }
    \seq_put_right:Nx \l__syl_holtext_seq { \exp_not:o \l__syl_tmpa_tl \c_space_tl (\exp_not:n {#3}) }
  }
\prg_new_protected_conditional:Npnn \syl_if_week_has_holiday:n #1 { TF }
  {
    \bool_set_false:N \l_tmpa_bool
    \seq_map_inline:Nn \l__syl_holjdn_seq
      {
        \bool_lazy_and:nnT { \int_compare_p:nNn {##1} > { #1 - 1 } } { \int_compare_p:nNn {##1} < { #1 + 5 } }
          { \bool_set_true:N \l_tmpa_bool }
      }
    \bool_if:NTF \l_tmpa_bool \prg_return_true: \prg_return_false:
  }
%% Week cell: "3  Jan 19" (the date in gray; in orange with a dagger if the week has a holiday).
%% Week 0 (fall) shows the first day of classes. Other cell text is printed unchanged.
\int_new:N \l__syl_mon_int
\cs_new_protected:Npn \syl@weekcell #1
  {
    \bool_if:NTF \l__syl_dated_bool
      { \regex_match:nnTF { \A\s*\d+\s*\Z } {#1}
      {
        \int_set:Nn \l__syl_mon_int { \int_compare:nNnTF {#1} = { 0 } { \l__syl_start_int } { \l__syl_week_int + 7 * ( #1 - 1 ) } }
        \syl_date_set:nN { \l__syl_mon_int } \l__syl_tmpa_tl
        #1 \enspace
        \syl_if_week_has_holiday:nTF { \int_compare:nNnTF {#1} = { 0 } { \l__syl_week_int - 7 } { \l__syl_mon_int } }
          { \makebox[3.2em][l]{ \footnotesize \color{sylaccent} \l__syl_tmpa_tl \textsuperscript{\dag} } }
          { \makebox[3.2em][l]{ \footnotesize \color{sylmuted} \l__syl_tmpa_tl } }
      }
      {#1} }
      {#1}
  }
\cs_new_protected:Npn \syl@schedulenote
  {
    \bool_if:NT \l__syl_dated_bool
      {
        { \footnotesize \color{sylmuted}
          \int_compare:nNnF { \l__syl_start_int } = { \l__syl_week_int }
            { \syl_date_set:nN { \l__syl_start_int } \l__syl_tmpa_tl
              Classes~begin~\syl_weekday:n { \l__syl_start_int },~\l__syl_tmpa_tl\c_space_tl(week~0).~ }
          Dates~are~the~Monday~of~each~week;~week~11~is~finals~week.
          \seq_if_empty:NF \l__syl_holtext_seq
            { ~ \textcolor{sylaccent}{\dag}\,No~classes:~ \seq_use:Nn \l__syl_holtext_seq { ;~ }. }
          \par }
      }
  }
\cs_new_eq:NN \syl@loadterm \syl_load_term:
\ExplSyntaxOff
\input{calendar.tex}
\AtBeginDocument{\syl@loadterm}

%% ------------------------------------------------------------------ schedule
%% \begin{schedule}{colspec}  Week & Topic & ... \\  rows ...  \end{schedule}
%% The first row is the header. Use \examrow at the start of a row to highlight it.
\NewTblrEnviron{syl@schedtbl}
\SetTblrInner[syl@schedtbl]{width=\linewidth,rowsep=2.5pt,colsep=5pt,
  row{1}={bg=sylaccent,fg=white,font=\sffamily\bfseries\small},
  row{even}={bg=sylpanel},rowhead=1}
\NewTableCommand\examrow{\SetRow{bg=sylaccent!14,font=\bfseries}}
\NewDocumentEnvironment{schedule}{O{} m +b}{% optional [note] prints under the table
  \begin{tcolorbox}[enhanced,colback=white,colframe=sylaccent,boxrule=0.8pt,arc=2pt,
      left=0pt,right=0pt,top=0pt,bottom=0pt,boxsep=0pt,before skip=8pt,after skip=4pt]
    \small\begin{syl@schedtbl}{colspec={#2},column{1}={cmd=\syl@weekcell},cell{1}{1}={cmd=\@firstofone}}#3\end{syl@schedtbl}%
  \end{tcolorbox}%
  \syl@schedulenote
  \IfBlankF{#1}{{\footnotesize\itshape\color{sylmuted}#1\par}}}{}

%% ------------------------------------------------------------------ shared parts
%% \coursepolicies       Course Policies section (policies.tex)
%% \universitystatements Student Support & University Policies section (university.tex)
\newcommand\coursepolicies{\clearpage\makeatletter\input{\syl@policiesfile.tex}\makeatother}
\newcommand\universitystatements{\clearpage\makeatletter\input{university.tex}\makeatother\syl@revline}
%% \majorsection{Title}  a \section that starts on a new page (used for the later, longer sections)
\newcommand\majorsection[1]{\clearpage\section{#1}}

%% AI policy icons, after the CTL AI syllabus statement icons:
%% none = slashed circle; minor = quarter; assignment = half; encouraged = full; custom = "!".
\newcommand\syl@aiicon[1]{%
  \begin{tikzpicture}[baseline=(c.center),line width=1.4pt]
    \node[circle,minimum size=30pt,inner sep=0pt] (c) at (0,0) {};
    \ifstrequal{#1}{none}{%
      \draw[BrickRed] (0,0) circle (13pt); \draw[BrickRed] (-9.2pt,9.2pt) -- (9.2pt,-9.2pt);}{}%
    \ifstrequal{#1}{minor}{%
      \fill[sylaccent] (0,0) -- (0,13pt) arc (90:0:13pt) -- cycle; \draw[sylaccent] (0,0) circle (13pt);}{}%
    \ifstrequal{#1}{assignment}{%
      \fill[sylaccent] (0,13pt) arc (90:-90:13pt) -- cycle; \draw[sylaccent] (0,0) circle (13pt);}{}%
    \ifstrequal{#1}{encouraged}{%
      \fill[sylaccent] (0,0) circle (13pt);}{}%
    \ifstrequal{#1}{custom}{%
      \draw[sylaccent] (0,0) circle (13pt);
      \node[sylaccent,font=\sffamily\bfseries\Large] at (0,0) {!};}{}%
  \end{tikzpicture}}
%% \begin{graybox}[icon]{Title} ... \end{graybox}  shaded panel matching the AI policy box
\NewDocumentEnvironment{graybox}{O{} m}{%
  \begin{tcolorbox}[enhanced,breakable,colback=sylpanel,colframe=sylpanel,arc=2pt,
      left=10pt,right=10pt,top=6pt,bottom=6pt,before skip=6pt,after skip=10pt]
  {\sffamily\bfseries\IfBlankF{#1}{\textcolor{sylaccent}{#1}\enspace}#2\par}\vspace{2pt}}
  {\end{tcolorbox}}
\newtcolorbox{syl@aibox}[1]{enhanced,colback=sylpanel,colframe=sylpanel,arc=2pt,
  left=8pt,right=10pt,top=6pt,bottom=6pt,sidebyside,lefthand width=36pt,sidebyside gap=10pt,
  sidebyside align=top seam,segmentation hidden,before skip=6pt,after skip=14pt}
\newcommand\syl@aipolicy[3]{% level, name, text
  \begin{syl@aibox}{}
    \syl@aiicon{#1}%
    \tcblower
    {\sffamily\bfseries #2\par}\vspace{2pt}#3%
  \end{syl@aibox}}

\endinput
