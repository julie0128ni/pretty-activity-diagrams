export const examples=[
{name:'01 · Sequential workflow',source:'i1 . i2 . i3 . C',metadata:{interactions:{i1:'Receive order',i2:'Validate payment',i3:'Ship product'}}},
{name:'02 · Guarded alternatives',source:'i1 . ((i2 . C) alt [approved, rejected] (i3 . C)) >> i4 . C',metadata:{interactions:{i1:'Review application',i2:'Approve request',i3:'Reject request',i4:'Notify applicant'}}},
{name:'03 · Fork and join',source:'i1 . C >> fork(i2 . C, i3 . C) >> join >> i4 . C',metadata:{interactions:{i1:'Receive order',i2:'Prepare invoice',i3:'Pack items',i4:'Dispatch order'}}},
{name:'04 · Swimlanes',source:'([swimlanes["Customer", "Warehouse"]]: (([inlane["Customer"]]: i1 . C) >> ([inlane["Warehouse"]]: i2 . C) >> ([inlane["Customer"]]: i3 . C)))',metadata:{interactions:{i1:'Submit order',i2:'Fulfill order',i3:'Receive package'}}},
{name:'05 · Loop',source:'i1 . C >> (loop(1,3)[retry]: i2 . C) >> i3 . C',metadata:{interactions:{i1:'Start request',i2:'Retry connection',i3:'Close request'}}},
{name:'06 · Signals and calls',source:'i1 . C >> ref VerifyOrder >> i3 . i2 . C',metadata:{interactions:{i1:{label:'Receive order',type:'accept'},i2:'Archive order',i3:{label:'Order ready',type:'send'}}}},
{name:'07 · Data and pins',source:'i1 . i2 . C',metadata:{interactions:{i1:{label:'Produce report',outputs:['report']},i2:{label:'Review report',inputs:['report']}},objects:[{id:'report',label:'Report : Document',type:'object'}],removeControlFlows:[['Produce report','Review report']],objectFlows:[{from:'Produce report',fromPin:'report',to:'report'},{from:'report',to:'Review report',toPin:'report'}],positions:{n1:{x:220,y:55},n2:{x:220,y:150},n5:{x:220,y:275},n3:{x:220,y:400},n4:{x:220,y:505}}}},
{name:'08 · Interruptible region',source:'([interrupt[i3: i4 . C]]: i1 . i2 . C)',metadata:{interactions:{i1:'Process order',i2:'Complete order',i3:'Cancel request',i4:'Rollback changes'}}},
{name:'09 · Flow and activity finals',source:'fork(i1 . 0, ([activityFinal]: i2 . ◉))',metadata:{interactions:{i1:'Finish local flow',i2:'Stop entire activity'}}}
];
