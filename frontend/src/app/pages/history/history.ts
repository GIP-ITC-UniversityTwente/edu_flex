import { ChangeDetectionStrategy, Component, inject, OnInit, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router, RouterModule } from '@angular/router';
import { LearningPathComponent } from 'spacesuite-learning-path-vis-lib';

import { ApiService } from '../../services/api.service';
import { ChatSessionService } from '../../services/chat-session.service';
import { ConfirmDialogService } from '../../components/confirm-dialog/confirm-dialog.service';
import { ToastService } from '../../components/toast/toast.service';
import { PathNotesComponent } from '../../components/path-notes/path-notes';
import { PathSummaryComponent } from '../../components/path-summary/path-summary';
import { ChatSessionDetail, ChatSessionSummary, EduflexLearningPath, PathCorrections, PlotResponse } from '../../models';
import { apiErrorMessage, emptyPathMessage, getPathFromLLMResponse } from '../../utils/utils';

/** One question and answer of a session, ready to render. */
interface Turn {
  question: string;
  askedAt: string;
  reply: PlotResponse | null;
  /** Why the reply has no path; null when it has one. */
  notice: string | null;
  path: EduflexLearningPath | null;
}

/**
 * The logged-in learner's chat history (D30): sessions on the left, the
 * selected session's turns on the right. `?session=<id>` selects one.
 */
@Component({
  selector: 'app-history-page',
  imports: [CommonModule, RouterModule, LearningPathComponent, PathNotesComponent, PathSummaryComponent],
  templateUrl: './history.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class HistoryPage implements OnInit {
  private readonly api = inject(ApiService);
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  private readonly confirmDialog = inject(ConfirmDialogService);
  private readonly toast = inject(ToastService);
  readonly chatSession = inject(ChatSessionService);

  readonly sessions = signal<ChatSessionSummary[]>([]);
  readonly loadingList = signal(true);
  readonly listError = signal<string | null>(null);

  readonly selected = signal<ChatSessionDetail | null>(null);
  readonly turns = signal<Turn[]>([]);
  readonly loadingDetail = signal(false);
  readonly detailError = signal<string | null>(null);
  /** Index of the turn whose path is drawn inline. */
  readonly openTurn = signal<number | null>(null);
  /** A corrected path is being rebuilt from the open turn (D37). */
  readonly rebuilding = signal(false);
  readonly rebuildMessage = signal<string | null>(null);

  ngOnInit(): void {
    this.loadSessions();
    this.route.queryParamMap.subscribe((params) => {
      const id = params.get('session');
      if (id) this.loadSession(id);
      else {
        this.selected.set(null);
        this.turns.set([]);
      }
    });
  }

  loadSessions(): void {
    this.loadingList.set(true);
    this.listError.set(null);
    this.api.getChatSessions().subscribe({
      next: (sessions) => {
        this.sessions.set(sessions);
        // The home page names the current session after the first reply's path; use the stored title.
        const current = sessions.find((s) => s.id === this.chatSession.currentId());
        if (current) this.chatSession.use(current);
        this.loadingList.set(false);
      },
      error: (err) => {
        this.listError.set(apiErrorMessage(err, 'Your history could not be loaded.'));
        this.loadingList.set(false);
      },
    });
  }

  select(session: ChatSessionSummary): void {
    this.router.navigate([], { queryParams: { session: session.id } });
  }

  /** Loads a session; with openLast, the newest turn's path is shown (after a rebuild). */
  private loadSession(id: string, openLast = false): void {
    this.loadingDetail.set(true);
    this.detailError.set(null);
    this.openTurn.set(null);
    this.rebuildMessage.set(null);
    this.api.getChatSession(id).subscribe({
      next: (detail) => {
        this.selected.set(detail);
        this.turns.set(this.toTurns(detail));
        if (openLast && this.turns().length) this.openTurn.set(this.turns().length - 1);
        this.loadingDetail.set(false);
      },
      error: (err) => {
        this.selected.set(null);
        this.turns.set([]);
        this.detailError.set(apiErrorMessage(err, 'This conversation could not be loaded.'));
        this.loadingDetail.set(false);
      },
    });
  }

  /** Pairs each learner message with the reply that follows it. */
  private toTurns(detail: ChatSessionDetail): Turn[] {
    const turns: Turn[] = [];
    for (const message of detail.messages) {
      if (message.role === 'user') {
        turns.push({ question: message.content, askedAt: message.created_at, reply: null, notice: null, path: null });
        continue;
      }
      const turn = turns.at(-1);
      if (!turn || turn.reply) continue;
      const reply = message.content;
      turn.reply = reply;
      turn.notice = emptyPathMessage(reply);
      // A /generate turn's question is the learner's text; a refine reply carries it (D37)
      turn.path =
        turn.notice === null
          ? getPathFromLLMResponse({ ...reply, learner_text: reply.learner_text ?? turn.question })
          : null;
    }
    return turns;
  }

  togglePath(index: number): void {
    this.openTurn.set(this.openTurn() === index ? null : index);
    this.rebuildMessage.set(null);
  }

  /** Rebuilds a turn's path with the learner's corrections as a new turn of this session (D37). */
  rebuild(turn: Turn, corrections: PathCorrections): void {
    const session = this.selected();
    if (!session || !turn.path || this.rebuilding()) return;
    this.rebuilding.set(true);
    this.rebuildMessage.set(null);
    this.api.refinePath(turn.path, corrections, session.id).subscribe({
      next: (response) => {
        this.rebuilding.set(false);
        const notice = emptyPathMessage(response);
        if (notice) {
          this.rebuildMessage.set(`${notice} Your path was not changed.`);
          return;
        }
        this.loadSession(session.id, true);
      },
      error: (err) => {
        this.rebuilding.set(false);
        this.rebuildMessage.set(apiErrorMessage(err, 'Rebuilding the path failed. Please try again.'));
      },
    });
  }

  /** Add the next generated path to this session, from the home page. */
  continueSession(session: ChatSessionDetail): void {
    this.chatSession.use(session);
    this.router.navigate(['/'], { fragment: 'plot' });
  }

  delete(session: ChatSessionSummary | ChatSessionDetail): void {
    this.confirmDialog
      .confirm({
        title: 'Delete conversation',
        message: `Delete '${session.title}' and all its turns? This cannot be undone.`,
        variant: 'warning',
        confirmLabel: 'Delete',
        cancelLabel: 'Cancel',
      })
      .then((confirmed) => {
        if (!confirmed) return;
        this.api.deleteChatSession(session.id).subscribe({
          next: () => {
            if (this.chatSession.currentId() === session.id) this.chatSession.clear();
            this.sessions.set(this.sessions().filter((s) => s.id !== session.id));
            if (this.selected()?.id === session.id) this.router.navigate([], { queryParams: {} });
            this.toast.success('Conversation deleted.');
          },
          error: (err) => this.toast.error(apiErrorMessage(err, 'The conversation could not be deleted.')),
        });
      });
  }

  courseTitles(reply: PlotResponse): string {
    return reply.trajectory.map((step) => step.title).join(' → ');
  }
}
