const stageScreens = Object.freeze({
  home: TitleScreen,
  story: CareerIntro,
  leagueDraw: FoundationClubs,
  clubs: FoundationClubs,
  recruit: SigningWeek,
  draftDraw: DraftDrawScreen,
  draft: DraftRoom,
  team: TeamScreen,
  season: SeasonScreen,
  result: ResultsScreen,
  finals: FinalsScreen,
  review: SeasonReviewScreen,
  archive: ArchiveScreen,
  legacy: Legacy,
  matchReveal: MatchPlaybackScreen,
  dynasty: DynastyStage,
});

function ownsStage(screen, props) {
  return Object.hasOwn(stageScreens, screen) && props != null && typeof props === 'object';
}

function renderStage(container, screen, props) {
  if (!ownsStage(screen, props)) throw Error("Unsupported stage presentation");
  const View = stageScreens[screen];
  renderPresentation(container, <View {...props}/>);
}

function releaseStage(container) {
  const root = presentationRoots.get(container);
  if (!root) return;
  root.unmount();
  presentationRoots.delete(container);
}

window.GCCV9 = Object.freeze({
  renderHud: (container, props) => renderPresentation(container, <GameHud {...props}/>),
  ownsDialog,
  renderDialog: (container, props) => {if(!ownsDialog(props.body))throw Error("Unsupported dialog presentation");return renderPresentation(container, <GameDialogShell {...props}/>);},
  ability: props => renderToStaticMarkup(<AbilityMeter {...props}/>),
  analysis: props => renderToStaticMarkup(<TeamAnalysis {...props}/>),
  matchup: props => renderToStaticMarkup(<Matchup {...props}/>),
  resultScoreCard: props => renderToStaticMarkup(<ResultScoreCard {...props}/>),
  draftCompanion: props => renderToStaticMarkup(<DraftCompanion {...props}/>),
  playerStatTables: props => renderToStaticMarkup(<PlayerStatTables {...props}/>),
  classicPlayback: props => renderToStaticMarkup(<ClassicPlayback {...props}/>),
  ownsStage,
  renderStage,
  releaseStage,
  historyRecords: props => renderToStaticMarkup(<HistoryRecords {...props}/>),
  archiveSeason: props => renderToStaticMarkup(<ArchiveSeason {...props}/>),
  seasonProgress: data => renderToStaticMarkup(<SeasonProgress data={data}/>),
  seasonContributors: props => renderToStaticMarkup(<SeasonContributors {...props}/>),
  inningsSpotlight: props => renderToStaticMarkup(<InningsSpotlight {...props}/>),
  legacy: props => renderToStaticMarkup(<Legacy {...props}/>),
  finalSquad: props => renderToStaticMarkup(<FinalSquad {...props}/>),
  finalCut: props => renderToStaticMarkup(<FinalCut {...props}/>),
  tradeOutcome: props => renderToStaticMarkup(<TradeOutcome {...props}/>),
  offseasonSteps: props => renderToStaticMarkup(<OffseasonSteps {...props}/>),
  seasonAnalysis: props => renderToStaticMarkup(<SeasonAnalysis {...props}/>),
  managementBrief: props => renderToStaticMarkup(<ManagementBrief {...props}/>),
  matchAwards: props => renderToStaticMarkup(<MatchAwards {...props}/>),
  matchWorm: props => renderToStaticMarkup(<MatchWorm {...props}/>),
  finalsHeader: props => renderToStaticMarkup(<FinalsHeader {...props}/>),
  nextMatch: props => renderToStaticMarkup(<NextMatch {...props}/>),
  knockout: props => renderToStaticMarkup(<KnockoutFixture {...props}/>),
  resultSummary: props => renderToStaticMarkup(<ResultSummary {...props}/>),
  resultAnalysis: props => renderToStaticMarkup(<ResultAnalysis {...props}/>),
  superOvers: props => renderToStaticMarkup(<SuperOvers {...props}/>),
  scorebook: props => renderToStaticMarkup(<Scorebook {...props}/>),
  venue: props => renderToStaticMarkup(<VenueSummary {...props}/>),
  seasonPlan: props => props?renderToStaticMarkup(<SeasonPlan {...props}/>):'',
  pitch: props => renderToStaticMarkup(<PitchBrief {...props}/>),
  pool: props => renderToStaticMarkup(<PlayerPool {...props}/>),
  draftSummary: props => renderToStaticMarkup(<DraftSummary {...props}/>),
  draftAnalysis: props => renderToStaticMarkup(<DraftAnalysis {...props}/>),
  playerSkills: props => renderToStaticMarkup(<PlayerSkills {...props}/>),
  playerPhases: props => renderToStaticMarkup(<PlayerPhases groups={props}/>),
  playerRecord: props => renderToStaticMarkup(<PlayerRecord record={props}/>),
});
