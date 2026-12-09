const classify=require('./classify.cjs');
module.exports=(output,context)=>{
  const {case: c,fixture}=JSON.parse(output);
  const actual=classify(c,fixture);
  const pass=actual===context.vars.expected;
  return {pass,score:pass?1:0,reason:'actual='+actual+' expected='+context.vars.expected};
};
