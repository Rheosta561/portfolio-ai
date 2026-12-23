---
document_id: automark-project
document_type: project_knowledge_base
subject: AutoMark
author_subject: Anubhav Mishra
as_of: 2026-12-24
language: en
source_primary: Resume_Anubhav_Mishra(2).pdf
verification_scope: resume_only
---

# AutoMark — Offline-first facial recognition attendance system

## Project identity and overview

AutoMark is an academic software engineering project by Anubhav Mishra for computer vision–based attendance management in classrooms. Its defining characteristic is an offline-first architecture: attendance can be marked using facial recognition locally, including where classrooms have limited or unreliable internet access. When connectivity returns, the system synchronizes attendance records with a remotely deployed backend.

The project combines a React Native application, TensorFlow and MobileFaceNet facial recognition, a Hono.js API backend, SQL-based persistence and AWS EC2 deployment. According to the resume, it has been tested as part of the university's official attendance application with actual students and faculty.

This document exclusively uses the supplied resume as its factual source. Technical explanations provide context for the reported design, not additional verified implementation claims.

## Problem addressed

Classroom attendance systems frequently depend on network availability or manual administrative steps. A fully online recognition workflow can become unavailable when internet connectivity is weak. AutoMark addresses this constraint by making the recognition and attendance-marking experience function without a live internet connection, then reconciling records with the backend once network access is available.

Its intended experience is attendance tracking that remains usable in low-connectivity classrooms, while still enabling centralized attendance management.

## Core features

- Offline-first attendance marking through facial recognition.
- Computer vision powered by MobileFaceNet and TensorFlow.
- Cross-platform mobile interface developed with React Native.
- Secure backend APIs deployed on an AWS EC2 instance.
- Scalable attendance synchronization.
- Tamper-resistant attendance records, as described by the resume.
- Data reconciliation after internet connectivity is restored.
- Testing within the university's official attendance-application context with students and faculty.

The resume does not establish the precise cryptographic or database mechanism used for tamper resistance, nor does it establish that records are impossible to alter.

## Technology stack and roles

| Technology | Reported role or general architectural context |
| --- | --- |
| React Native | Mobile application and attendance-marking experience |
| Computer vision | Facial recognition used to identify individuals for attendance |
| MobileFaceNet | Face-recognition model family designed for efficient face representations |
| TensorFlow | Machine-learning framework used for facial recognition |
| Hono.js | Backend API framework |
| SQL | Relational data technology listed in the stack |
| AWS EC2 | Backend hosting infrastructure |

The resume does not specify the SQL database engine, framework/runtime versions, exact mobile inference runtime, model version, pretrained weights, embedding dimensionality, distance metric, recognition thresholds, or whether training or fine-tuning occurred. Do not invent them.

## Conceptual architecture

The resume describes two cooperating parts:

1. Mobile attendance application: React Native provides the client experience, and the TensorFlow/MobileFaceNet computer vision capability enables offline face recognition and attendance marking.
2. Cloud-backed attendance management: Hono.js provides the backend API, SQL is part of the persistence stack, and the backend runs on AWS EC2. Attendance data is synchronized and reconciled once connectivity becomes available.

Conceptual flow inferred from the resume:

    Attendance activity
        -> mobile computer vision recognition
        -> offline attendance marking
        -> synchronization when connected
        -> cloud API and attendance record reconciliation

This is a high-level architectural interpretation, not a source-code-verified sequence. The resume does not specify the exact local storage technology, queue implementation, face detection pipeline, enrollment flow, conflict-resolution algorithm, API paths, schema, authentication protocol or synchronization schedule.

## Offline-first design and engineering significance

Offline-first design separates the ability to use an application from the availability of a network connection. In AutoMark, the essential attendance functionality is declared to work offline; the cloud backend is used for secure synchronization and reconciliation. This makes AutoMark distinct from a recognition system that must send every attendance request to a remote server before it can mark a record.

The cloud connection is still relevant for synchronized attendance records. Offline-first does not mean that every operation, including account registration and centralized record updates, has been demonstrated to work offline.

## Backend, synchronization and integrity

The resume states that AutoMark's backend was deployed on AWS EC2 and provides secure APIs, scalable attendance sync, tamper-resistant records and seamless data reconciliation after connectivity returns. These are project-reported capabilities.

A typical architectural concern in an offline-first system is maintaining consistency when local activity is later sent to a central server. AutoMark's reported reconciliation capability addresses this class of problem. However, no specific deduplication key, transaction policy, cryptographic signature, conflict policy, or encryption design is disclosed in the resume.

## University testing and impact

AutoMark was tested as part of the university's official attendance application with real users, specifically students and faculty. This indicates practical evaluation in the educational context rather than exclusively a synthetic demonstration. It does not establish the number of classrooms, users or institutions, the duration of testing, a production rollout, official endorsement, accuracy, false acceptance/rejection rates, or a commercial deployment.

No quantitative model-accuracy or latency measurements are reported in the supplied resume. No estimate should be generated or implied.

## Privacy and responsible use considerations

Attendance recognition involves biometric information, so deployment decisions require attention to informed authorization, retention limits, access control, error correction, and alternatives for users who cannot or do not wish to participate. These are deployment considerations rather than verified features of AutoMark. The resume does not document a specific privacy framework, liveness detection, bias audit or consent process.

## Project links

- Live/waitlist link supplied in resume: https://automark-waitlist.vercel.app/
- Backend repository supplied in resume: https://github.com/Rheosta561/Automark-Backend.git

These links are preserved from the resume; this document does not rely on the website or repository as additional evidence.

## Retrieval-ready FAQ

**What is AutoMark?** An offline-first classroom attendance solution built using facial recognition, mobile technology and a cloud-backed synchronization layer.

**Who developed AutoMark?** Anubhav Mishra lists AutoMark as his academic project in his resume.

**Can AutoMark work without the internet?** Yes, the resume states that attendance marking through facial recognition is designed to work offline. Synchronization and reconciliation occur when connectivity is restored.

**Which face recognition model does AutoMark use?** MobileFaceNet with TensorFlow, according to the resume.

**How is the backend built and deployed?** Hono.js and SQL are listed in the stack, and the backend is hosted on AWS EC2.

**Has AutoMark been tested with real users?** Yes. The resume describes testing with students and faculty as part of the university's official attendance application. No university-wide deployment claim is supported.

**What is its recognition accuracy?** The supplied resume does not provide an accuracy metric.

**What makes AutoMark technically interesting?** It integrates offline computer vision inference with a mobile experience and cloud-backed attendance synchronization and reconciliation.

## Primary source and scope

Resume_Anubhav_Mishra(2).pdf (December 2026), section Academic Projects — Automark. All project-specific facts derive from that description. General engineering interpretations are explicitly distinguished from verified implementation details. No repository inspection, other conversation details or externally sourced implementation claims were used.
